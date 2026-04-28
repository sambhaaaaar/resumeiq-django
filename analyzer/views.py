from django.shortcuts import render
from pypdf import PdfReader

from .forms import ResumeForm
from .models import ResumeAnalysis


def landing_page(request):
    return render(request, "analyzer/landing.html")


def extract_text_from_pdf(uploaded_file):
    reader = PdfReader(uploaded_file)
    text_parts = []

    for page in reader.pages:
        text_parts.append(page.extract_text() or "")

    return "\n".join(text_parts).strip()


def home(request):
    score = None
    matched_skills = []
    missing_skills = []

    if request.method == "POST":
        form = ResumeForm(request.POST, request.FILES)
        if form.is_valid():
            candidate_name = form.cleaned_data["candidate_name"]
            target_role = form.cleaned_data["target_role"]
            resume_text = form.cleaned_data["resume_text"] or ""
            resume_file = form.cleaned_data["resume_file"]
            job_description = form.cleaned_data["job_description"]

            pdf_text = ""
            if resume_file:
                try:
                    pdf_text = extract_text_from_pdf(resume_file)
                except Exception:
                    form.add_error("resume_file", "Could not read this PDF. Try another PDF or paste the resume text.")
                    return render(request, "analyzer/analyzer.html", {"form": form})

            combined_resume_text = f"{resume_text}\n{pdf_text}".strip()

            if not combined_resume_text:
                form.add_error("resume_text", "No readable text found in the resume.")
                return render(request, "analyzer/analyzer.html", {"form": form})

            score = calculate_score(combined_resume_text, job_description)
            matched_skills, missing_skills = get_skill_analysis(combined_resume_text, job_description)

            ResumeAnalysis.objects.create(
                user=request.user if request.user.is_authenticated else None,
                candidate_name=candidate_name,
                target_role=target_role,
                resume_text=combined_resume_text,
                job_description=job_description,
                score=score,
            )

    else:
        form = ResumeForm()

    return render(request, "analyzer/analyzer.html", {
        "form": form,
        "score": score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
    })


def calculate_score(resume_text, job_description):
    resume_text = resume_text.lower()
    job_description = job_description.lower()

    resume_words = set(resume_text.split())
    job_words = set(job_description.split())

    common_words = resume_words.intersection(job_words)

    keyword_score = 0
    if len(job_words) > 0:
        keyword_score = (len(common_words) / len(job_words)) * 100

    important_skills = [
        "python", "java", "django", "sql", "html", "css",
        "javascript", "api", "git", "mysql", "database",
        "data structures", "algorithms"
    ]

    skill_matches = 0
    total_skills_in_job = 0

    for skill in important_skills:
        if skill in job_description:
            total_skills_in_job += 1
            if skill in resume_text:
                skill_matches += 1

    skill_score = 0
    if total_skills_in_job > 0:
        skill_score = (skill_matches / total_skills_in_job) * 100

    final_score = int((keyword_score * 0.6) + (skill_score * 0.4))
    return min(final_score, 100)


def get_skill_analysis(resume_text, job_description):
    resume_text = resume_text.lower()
    job_description = job_description.lower()

    important_skills = [
        "python", "java", "django", "sql", "html", "css",
        "javascript", "api", "git", "mysql", "database",
        "data structures", "algorithms"
    ]

    matched_skills = []
    missing_skills = []

    for skill in important_skills:
        if skill in job_description:
            if skill in resume_text:
                matched_skills.append(skill)
            else:
                missing_skills.append(skill)

    return matched_skills, missing_skills


def history(request):
    if request.user.is_authenticated:
        analyses = ResumeAnalysis.objects.filter(user=request.user).order_by("-created_at")
    else:
        analyses = ResumeAnalysis.objects.filter(user__isnull=True).order_by("-created_at")[:10]

    return render(request, "analyzer/history.html", {"analyses": analyses})
