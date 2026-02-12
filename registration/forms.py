from django import forms
from .models import Registrant

class RegistrantForm(forms.ModelForm):
    class Meta:
        model = Registrant
        fields = '__all__'
        exclude = ['submitted_at']

    def clean(self):
        cleaned_data = super().clean()
        occupation = cleaned_data.get('occupation')
        question_type = cleaned_data.get('question_type')
        
        if occupation == 'Student' and (not cleaned_data.get('institution') or not cleaned_data.get('level')):
            raise forms.ValidationError("Students must enter their institution and level.")
        if occupation == 'Worker' and not cleaned_data.get('profession'):
            raise forms.ValidationError("Workers must enter their profession.")
        if question_type == 'Text' and not cleaned_data.get('question_text'):
            raise forms.ValidationError("Please provide your question as text.")
        if question_type == 'Audio' and not cleaned_data.get('question_audio'):
            raise forms.ValidationError("Please upload an audio file for your question.")
        
        return cleaned_data