from  django import forms
from .models import ContactMessage

class SearchPost(forms.Form):
    query = forms.CharField()


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["name", "surname", "email", "subject", "message"]
