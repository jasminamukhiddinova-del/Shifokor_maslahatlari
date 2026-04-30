from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.utils import timezone
from django.conf import settings
from .models import Profile, Message, Advice, Article
from .forms import UzbekUserCreationForm, LoginForm, AdviceForm, ArticleForm
import json
from .models import Comment
from .forms import CommentForm, EditProfileForm
from django.contrib import messages



def home(request):
    return render(request, 'doctor/index.html')


@login_required(login_url='/registration/login/')
def profile_view(request):
    return render(request, 'doctor/profile.html')



@login_required(login_url='/registration/login/')
def edit_profile_view(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        form = EditProfileForm(request.POST, request.FILES, instance=profile, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profil muvaffaqiyatli yangilandi ✅")
            return redirect('profile')
    else:
        form = EditProfileForm(instance=profile, user=request.user)
    
    return render(request, 'doctor/edit_profile.html', {'form': form})

def register_view(request):
    if request.method == 'POST':
        form = UzbekUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)

            role = form.cleaned_data.get('role')
            profile, created = Profile.objects.get_or_create(user=user, defaults={'role': role})

            if role == 'doctor':
                return redirect('doctor_dashboard')   # ✅ TUZATILDI
            if role == 'patient':
                return redirect('patient_dashboard')  # ✅ TUZATILDI
    else:
        form = UzbekUserCreationForm()

    return render(request, 'doctor/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                if hasattr(user, 'profile'):
                    if user.profile.role == 'doctor':
                        return redirect('doctor_dashboard')
                    elif user.profile.role == 'patient':
                        return redirect('patient_dashboard')
                return redirect('home')
            else:
                messages.error(request, "Login yoki parol noto'g'ri.")
    else:
        form = LoginForm()
    return render(request, 'doctor/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login') 


# ---------------- Dashboard ----------------

@login_required(login_url='/registration/login/')
def doctor_dashboard(request):
    return render(request, 'doctor/doctor_dashboard.html')


@login_required(login_url='/registration/login/')
def patient_dashboard(request):
    doctors = Profile.objects.filter(role='doctor')
    return render(request, 'doctor/patient_dashboard.html', {'doctors': doctors})


@login_required(login_url='/registration/login/')
def patient_list(request):
    patients = Profile.objects.filter(role='patient')  
    return render(request, 'doctor/patient_list.html', {'patients': patients})

@login_required(login_url='/registration/login/')
def doctor_list(request):
    doctors = Profile.objects.filter(role='doctor')
    return render(request, 'doctor/doctor_list.html', {'doctors': doctors})

# ---------------- Article ----------------

@login_required
def article_list(request):
    articles = Article.objects.all().order_by('-uploaded_at')
    return render(request, 'doctor/article_list.html', {'articles': articles})


@login_required
def article_create(request):
    if not hasattr(request.user, 'profile') or request.user.profile.role != 'doctor':
        return redirect('home')

    if request.method == 'POST':
        form = ArticleForm(request.POST, request.FILES)
        if form.is_valid():
            article = form.save(commit=False)
            article.doctor = request.user
            article.save()
            return redirect('article_list') 
    else:
        form = ArticleForm()
    return render(request, 'doctor/article_form.html', {'form': form})


@login_required
def article_list_for_patients(request):
    if not hasattr(request.user, 'profile') or request.user.profile.role != 'patient':
        return redirect('home')
    articles = Article.objects.all().order_by('-uploaded_at')
    return render(request, 'doctor/patient_article_list.html', {'articles': articles})

@login_required
def article_detail(request, pk):
    article = get_object_or_404(Article, pk=pk)
    return render(request, 'doctor/article_detail.html', {'article': article})

# ---------------- Advice ----------------

@login_required
def advice_list(request):
    advices = Advice.objects.all().order_by('-created_at')
    return render(request, 'doctor/advice_list.html', {'advices': advices})


@login_required
def advice_create(request):
    if not hasattr(request.user, 'profile') or request.user.profile.role != 'doctor':
        return redirect('home')

    if request.method == 'POST':
        form = AdviceForm(request.POST)
        if form.is_valid():
            advice = form.save(commit=False)
            advice.doctor = request.user
            advice.save()
            return redirect('advice_list')
    else:
        form = AdviceForm()
    return render(request, 'doctor/advice_form.html', {'form': form})


@login_required
def advice_list_for_patients(request):
    advices = Advice.objects.all()
    return render(request, 'doctor/patient_advice_list.html', {'advices': advices})


@login_required(login_url='/registration/login/')
def advice_detail(request, pk):
    advice = get_object_or_404(Advice, pk=pk)
    return render(request, 'doctor/advice_detail.html', {'advice': advice})


# ---------------- Chat ----------------

@login_required(login_url='/registration/login/')
def chat_view(request, user_id):
    other_user = get_object_or_404(User, id=user_id)
    msgs = Message.objects.filter(
        sender__in=[request.user, other_user],
        receiver__in=[request.user, other_user]
    ).order_by('timestamp')
    return render(request, 'doctor/chat.html', {
        'other_user': other_user,
        'messages': msgs
    })


@login_required(login_url='/registration/login/')
def chat_messages(request, user_id):
    other_user = get_object_or_404(User, id=user_id)
    messages_qs = Message.objects.filter(
        sender__in=[request.user, other_user],
        receiver__in=[request.user, other_user]
    ).order_by('timestamp')
    return render(request, 'doctor/chat_messages.html', {'messages': messages_qs})


# ---------------- Send Message ----------------

def send_message(request):
    if request.method == "POST":
        msg = request.POST.get("message")
        messages.success(request, "Xabaringiz yuborildi ✅")
        return redirect("home")
    return redirect("home")


# ---------------- Comments ----------------

@login_required(login_url='/registration/login/')
def comments_view(request):
    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.user = request.user
            comment.save()
            return redirect("comments")
    else:
        form = CommentForm()

    all_comments = Comment.objects.all().order_by("-created_at")
    return render(request, "doctor/comments.html", {"form": form, "comments": all_comments})