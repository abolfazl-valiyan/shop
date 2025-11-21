from django import forms
from .models import Order
class PhoneValidationForm(forms.Form):
    phone = forms.CharField(label='شماره همراه:', max_length=11)
    def clean_phone(self):
        phone = self.cleaned_data['phone']
        if phone.isdigit():
            return phone
        else:
            raise forms.ValidationError('Phone number must be numeric')

class OrderCreateForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['first_name','last_name','phone','address','postal_code','province','city']