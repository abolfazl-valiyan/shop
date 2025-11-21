from django import forms
from django.contrib.auth.forms import UserCreationForm,UserChangeForm
from django.contrib.auth.models import User

from .models import *
class ShopUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model =ShopUser
        fields = ('phone', 'first_name','last_name', 'is_staff', 'is_active','address')
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if self.instance.pk:
            if ShopUser.objects.filter(phone=phone).exclude(pk=self.instance.pk).exists():
                raise forms.ValidationError("Phone number already in use.")
        else:
            if ShopUser.objects.filter(phone=phone).exists():
                raise forms.ValidationError("Phone number already in use.")
        if not phone.isdigit():
            raise forms.ValidationError("Phone number must be entered in the format: '+phone)")
        if not phone.startswith('09'):
            raise forms.ValidationError("Phone number must be entered in the format: '09')")
        if len(phone) != 11:
            raise forms.ValidationError("phone must be 11 characters long")
        return phone
class ShopUserChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model =ShopUser
        fields = ('phone', 'first_name','last_name', 'is_staff', 'is_active','address')

        def clean_phone(self):
            phone = self.cleaned_data.get('phone')
            if self.instance.pk:
                if ShopUser.objects.filter(phone=phone).exclude(pk=self.instance.pk).exists():
                    raise forms.ValidationError("Phone number already in use.")
            else:
                if ShopUser.objects.filter(phone=phone).exists():
                    raise forms.ValidationError("Phone number already in use.")
            if not phone.isdigit():
                raise forms.ValidationError("Phone number must be entered in the format: '+phone)")
            if not phone.startswith('09'):
                raise forms.ValidationError("Phone number must be entered in the format: '09')")
            if len(phone) != 11:
                raise forms.ValidationError("phone must be 11 characters long")
            return phone