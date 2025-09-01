from django.forms import ModelForm
from .models import *

class sinupform(ModelForm):
    class Meta:
        model=Sinup
        fields='__all__'