from django.shortcuts import render
from.forms import *
from .models import *
from django.shortcuts import render
from .forms import sinupform
from .models import Sinup
import requests
from django.shortcuts import redirect
def login(request):
    if request.method == "POST":
        log_email = request.POST.get("email")
        log_password = request.POST.get("password")

        user = Sinup.objects.filter(email=log_email).first()
        if user:
            if log_password == user.password:
                request.session['log_user'] = user.name  
                return redirect("flash_prompt")
            else:
                return render(request, "login.html", {"error": "Wrong password"})
        else:
            return render(request, "login.html", {"error": "Email not found"})

    return render(request, 'login.html')

def sinup(request):
    forms = {
        'addsinup': sinupform()
    }

    if request.method == "POST":
        value = sinupform(request.POST)
        if value.is_valid():
            value.save()
            return render(request,'login.html')  

    return render(request, 'sinup.html', forms)

GEMINI_API_KEY = ""

def flash_prompt(request):
    categories = []
    user_name=request.session.get('log_user')
    if request.method == "POST":
        query = request.POST.get("query")
        request.session['call_quary']=query
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}"
        headers = {
            "Content-Type": "application/json"
        }

        prompt = f"""
        Create a study plan for {query}.
        Group it into main categories like Web Development, App Development, etc.
        Use this format only:

        Category Name:
        - Topic 1
        - Topic 2

        Only return this structure. No explanation.
        """

        data = {
            "contents": [
                {
                    "parts": [
                        {"text": prompt}
                    ]
                }
            ]
        }

        try:
            response = requests.post(url, headers=headers, json=data)
            if response.status_code == 200:
                output = response.json()['candidates'][0]['content']['parts'][0]['text']
                lines = output.strip().split('\n')

                for line in lines:
                    if line.strip().endswith(":"):
                        category = line.strip().replace(":", "")
                        categories.append(category)
            else:
                categories = [f"Gemini error: {response.text}"]
        except Exception as e:
            categories = [f"Request failed: {str(e)}"]

    return render(request, "search.html", {"categories": categories,"name":user_name})

def planshow(request):
    topics = []
    query = request.GET.get("category", "")
    topic_query=request.session.get('call_quary')
    if query:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}"
        headers = {"Content-Type": "application/json"}

        prompt = f"""
        You are a study planner assistant.

        Create a study plan for the topic: {topic_query,query}

        For each sub-topic, provide:
        1. Notes link (W3Schools, GFG, etc.)
        2. YouTube video (beginner-friendly)
        3. 20 questions quiz link (MCQ or practice)

        Format:

        Topic: HTML
        Notes: https://...
        Video: https://...
        Quiz: https://...

        Max 8 topics. No extra text.
        """

        data = {
            "contents": [
                {
                    "parts": [
                        {"text": prompt}
                    ]
                }
            ]
        }

        try:
            response = requests.post(url, headers=headers, json=data)
            if response.status_code == 200:
                output = response.json()['candidates'][0]['content']['parts'][0]['text']
                lines = output.strip().split('\n')

                current = {}
                for line in lines:
                    if line.startswith("Topic:"):
                        if current:
                            topics.append(current)
                        current = {"topic": line.replace("Topic:", "").strip()}
                    elif line.startswith("Notes:"):
                        current["notes"] = line.replace("Notes:", "").strip()
                    elif line.startswith("Video:"):
                        current["video"] = line.replace("Video:", "").strip()
                    elif line.startswith("Quiz:"):
                        current["quiz"] = line.replace("Quiz:", "").strip()
                if current:
                    topics.append(current)
        except Exception as e:
            print("Error in planshow:", e)

    return render(request, "planshow.html", {"topics": topics, "query": query})

def add_to_dashboard(request):
    if request.method == "POST":
        category = request.POST.get("category")

        dashboard = request.session.get('dashboard', [])
        if category not in dashboard:
            dashboard.append(category)
            request.session['dashboard'] = dashboard  
    categories = []

    if request.method == "POST":
        query = request.POST.get("query")
        request.session['call_quary']=query
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}"
        headers = {
            "Content-Type": "application/json"
        }

        prompt = f"""
        Create a study plan for {query}. 
        Group it into main categories like Web Development, App Development, etc.
        Use this format only:

        Category Name:
        - Topic 1
        - Topic 2

        Only return this structure. No explanation.
        """

        data = {
            "contents": [
                {
                    "parts": [
                        {"text": prompt}
                    ]
                }
            ]
        }

        try:
            response = requests.post(url, headers=headers, json=data)
            if response.status_code == 200:
                output = response.json()['candidates'][0]['content']['parts'][0]['text']
                lines = output.strip().split('\n')

                for line in lines:
                    if line.strip().endswith(":"):
                        category = line.strip().replace(":", "")
                        categories.append(category)
            else:
                categories = [f"Gemini error: {response.text}"]
        except Exception as e:
            categories = [f"Request failed: {str(e)}"]

    return render(request, "search.html", {"categories": categories})
def remove_from_dashboard(request): 
    if request.method == "POST":
        category = request.POST.get("category")
        dashboard = request.session.get('dashboard', [])

        if category in dashboard:
            dashboard.remove(category)
            request.session['dashboard'] = dashboard
        return redirect("dashboard")  
    else:
        return redirect("dashboard")  
def dashboard(request):
    dashboard = request.session.get('dashboard', [])
    return render(request, "dashboard.html", {"dashboard": dashboard})
def show_questions(request):
    topic = request.GET.get("topic", "")
    questions = []

    if topic:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}"
        headers = {"Content-Type": "application/json"}

        prompt = f"""
        Give me 10 multiple choice questions with options and answers for topic "{topic}".
        Format:

        Q: What is HTML?
        a) A programming language
        b) A markup language
        c) A database
        d) A compiler
        Answer: b)
        """

        data = {
            "contents": [{"parts": [{"text": prompt}]}]
        }

        try:
            response = requests.post(url, headers=headers, json=data)
            if response.status_code == 200:
                text = response.json()['candidates'][0]['content']['parts'][0]['text']
                blocks = text.strip().split('\n\n')

                for block in blocks:
                    lines = block.strip().split('\n')
                    if len(lines) >= 6:
                        question = lines[0].replace("Q: ", "")
                        options = [line for line in lines[1:5]]
                        answer = lines[5].replace("Answer:", "").strip()
                        questions.append({
                            "question": question,
                            "options": options,
                            "answer": answer
                        })

                request.session['quiz_data'] = questions  

        except Exception as e:
            questions = []

    return render(request, "question.html", {"topic": topic, "questions": questions})
def submit_quiz(request):
    score = 0
    total = 0
    user_answers = {}
    quiz_data = request.session.get("quiz_data", [])

    if request.method == "POST" and quiz_data:
        for i, q in enumerate(quiz_data):
            user_answer = request.POST.get(f"q{i}")
            correct_answer = q['answer'].strip().lower()
            total += 1

            user_answers[q['question']] = {
                "your": user_answer,     
                "correct": correct_answer
            }

            if user_answer == correct_answer:
                score += 1

    return render(request, "result.html", {
        "score": score,
        "total": total,
        "user_answers": user_answers
    })

