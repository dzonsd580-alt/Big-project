from django.shortcuts import render ,redirect , get_object_or_404
from .froms import Registration
import secrets
from .models import Emailcode
from django.core.mail import send_mail
from django.contrib.auth import login, get_user_model,authenticate,logout
import secrets
from django.contrib.auth.password_validation import validate_password

def register(request):
    if request.method=='POST':
        form= Registration(request.POST)
        if form.is_valid():
            user=form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.is_active=False
            user.save()

            code=(secrets.randbelow(899999)+100000)
            Emailcode.objects.create(user=user ,code=code)

            send_mail(
                subject='Confirm code Bazaar',
                message=f'Your verify code {code}',
                from_email=None,
                recipient_list=[user.email],
            )
            return redirect('verify-code', pk=user.pk)
    else:
        form=Registration()
    return render(request,'verification/register.html',{'form':form})

User= get_user_model()

def verify_code(request,pk):
    user=get_object_or_404(User,pk=pk)
    error=None

    if request.method=='POST':
        code_input=request.POST.get('code', '').strip()
        email_code=Emailcode.objects.filter(user=user).last()


        if email_code and code_input==email_code:
            user.is_active=True
            user.save()
            email_code.delete()
            login(request,user,backend='django.contrib.auth.backends.ModelBackend')
        else:
            error='Wrong code try again'
        return render(request, 'verification/verify_code.html', {'user':user,'error':error})


def resend_code(request,pk):
    user=get_object_or_404(User,pk=pk)

    Emailcode.objects.filter(user=user).delete()
    code=(secrets.randbelow(899999)+100000)
    Emailcode.objects.create(user=user,code=code)

    send_mail(
        subject='Bazaar verify code',
        message=f'This your resended verify code {code}',
        from_email=None,
        recipient_list=[user.email],
    )

    return redirect('verify-code', pk=user.pk)

def login_(request):
    error=None
    if request.method=='POST':
        login_input=request.POST.get('username','').strip()
        password=request.POST.get('password','')

        user=authenticate(request,username=login_input, password=password)

        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            error='Invalid email/username or password, or account is not verified.'

    return render(request, 'verification/login.html',{'user':user,'error':error})

def logout_(request):
    if request.method=='POST':
        logout(request)
    return redirect('home')


def reset_password(request):
    error=None
    if request.method=='POST':
        email=request.POST.get('email','').strip()
        user=User.objects.filter(email_iexact=email,is_active=True).first()

        if not user:
            error='No user find with this email'
        else:
            Emailcode.objects.filter(user=user).delete()
            code=(secrets.randbelow((899999)+100000))
            Emailcode.objects.create(user=user,code=code)

            send_mail(
                subject='Code for reset password',
                message=f'here is code {code}',
                from_email=None,
                recipient_list=[user.email],
            )
            return redirect('reset_password', pk=user.pk)
        return render(request,'verification/reset_password.html', {'error':error})


def password_confirm(reqeust,pk):
    user=get_object_or_404(User,pk=pk)

    errors=[]

    if reqeust.method=='POST':
        code_input=reqeust.POST.get('code','').strip()
        new_password=reqeust.POST.get('password','')
        confirm_password=reqeust.POST.get('confirm_password','')

        email_code=Emailcode.objects.filter(user=user).last()

        if not email_code or code_input!=email_code:
            errors.append('Wrong verification')

        if new_password != confirm_password:
            errors.append('Passwords dont match')

        if not errors:
            try:
                validate_password(new_password, user=user)
            except Exception as e:
                errors.extend(e.messages)

        if not errors:
            user.set_password(new_password)
            user.save()
            email_code.delete()
            return redirect('login')
        return render(reqeust,'verification/password_confirm.html',{'user_obj':user, 'errors':errors})
