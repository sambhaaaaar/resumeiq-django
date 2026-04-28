from django import forms


class ResumeForm(forms.Form):
    candidate_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={"placeholder": "Enter your full name"})
    )
    target_role = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={"placeholder": "Example: Software Engineer"})
    )
    resume_text = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"placeholder": "Paste your resume here..."})
    )
    resume_file = forms.FileField(required=False)
    job_description = forms.CharField(
        widget=forms.Textarea(attrs={"placeholder": "Paste the job description here..."})
    )

    def clean_resume_file(self):
        resume_file = self.cleaned_data.get("resume_file")
        if resume_file:
            if not resume_file.name.lower().endswith(".pdf"):
                raise forms.ValidationError("Please upload a PDF file.")
        return resume_file

    def clean(self):
        cleaned_data = super().clean()
        resume_text = cleaned_data.get("resume_text")
        resume_file = cleaned_data.get("resume_file")

        if not resume_text and not resume_file:
            raise forms.ValidationError("Paste resume text or upload a PDF.")
        return cleaned_data
