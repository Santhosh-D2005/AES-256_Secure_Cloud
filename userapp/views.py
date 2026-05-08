from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect, get_object_or_404,reverse
from django.http import HttpResponse
from django.contrib import messages
from django.conf import settings
from django.template import loader
# Create your views here.
from django.shortcuts import render
from . import views
import pathlib 
from  mainapp import views
from .models import *
from adminapp.models import *
from mainapp.models import *
from django.core.mail import EmailMessage
from django.views.decorators.cache import cache_control
from django.utils.cache import add_never_cache_headers
from cryptography.fernet import Fernet, MultiFernet
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend
import base64
import requests
from django.utils.crypto import get_random_string
import os.path


def encrypt_aes256(data, key):
    # key should be 32 bytes for AES-256
    iv = os.urandom(16)
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    encryptor = cipher.encryptor()
    
    padder = padding.PKCS7(128).padder()
    padded_data = padder.update(data) + padder.finalize()
    
    encrypted_content = encryptor.update(padded_data) + encryptor.finalize()
    # Prepend IV to the encrypted content
    return base64.b64encode(iv + encrypted_content).decode('utf-8')

def decrypt_aes256(encrypted_data_b64, key):
    encrypted_data = base64.b64decode(encrypted_data_b64)
    iv = encrypted_data[:16]
    actual_encrypted_content = encrypted_data[16:]
    
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    
    padded_data = decryptor.update(actual_encrypted_content) + decryptor.finalize()
    
    unpadder = padding.PKCS7(128).unpadder()
    data = unpadder.update(padded_data) + unpadder.finalize()
    return data




@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def user_home (request):
    try:
        user_email = request.session.get("email")
        if not user_email:
            return redirect("home")
        data = User_Register.objects.get(user_email=user_email)
        data1 = data.assign_id
        data2 = Upload_file.objects.filter(user_id=data1).count()
        data3 = Request_file.objects.filter(user_id=data1).count()
        data4 = Request_file.objects.filter(user_id=data1, status="Accept").count()
        
    except Exception as e:
        print(f"Error in user_home: {e}")
        return redirect("home")
        
    return render(request, './user/index.html', {'view_user' : data, 'view1' : data2, 'view2' : data3, 'view3': data4})

@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def upload_file(request):
    try:
        user_email = request.session.get("email")
        if not user_email:
            return redirect("home")
        data = User_Register.objects.get(user_email=user_email)
        data1 = data.user_name
        if request.method == "POST" and request.FILES["file1"]  :
            name = request.POST['name']
            decription = request.POST['decription']
            filename = request.FILES['file1']
            size = request.POST['size']
            file_type = pathlib.Path(f'{filename}').suffix
            print(file_type)
            file_data = "none"
            
            # AES-256 Key generation (32 bytes)
            key_bytes = os.urandom(32)
            key = base64.b64encode(key_bytes).decode('utf-8')
            
            upload_file_obj = Upload_file.objects.create(user_name=data1,decription=decription,user_file = filename,
            file_name=name, file_type=file_type, file_size=size, Key=key, file_data=file_data,user=data )
            upload_file_obj.save()
            print(filename)

            data_root = (settings.MEDIA_ROOT+"\\User\\Files\\")
            data_file_path = (data_root +f'{filename}')
            print(data_file_path)
            
            # Read file content
            with open(data_file_path, 'rb') as obj:
                datafile = obj.read()
            
            # Encrypt using AES-256
            encrypted_files = encrypt_aes256(datafile, key_bytes)
            
            # Write encrypted content back to file
            with open(data_file_path, 'w') as f:
                f.write(encrypted_files)
            
            d = Upload_file.objects.get(Key=key)
            d.file_data = encrypted_files
            d.save()

            messages.success(request, "successfully Done") 
    except Exception as e:
        print(f"Error in upload_file: {e}")
        return redirect("home") 

    return render (request, './user/upload-files.html', {'view_user' : data})

@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def logout(request):
    del request.session["email"]
    return redirect('home')
    

def dami(request, id):
    
    context = {
        
    }
    if request.method == "POST" :
        screat_key = request.POST['screat_key']
        post_key = request.POST['key']
        
        k = Request_file.objects.get(id=id)
        print(k)
        key = k.Key
        sec_key = k.screat_key
        filename = k.user_file
        
        print(filename)
        E= os.path.basename(f'{filename}')
        print(E)

        if key == post_key and screat_key == sec_key:
            print(f'DEBUG KEY: {repr(key)}'); key_bytes = base64.b64decode(key.strip().encode('ascii'))
            path = (settings.MEDIA_ROOT).replace('\\', '/')
            print(path)
            data1 = (path+"/" +f'{filename}')
            print(data1)
            
            with open(data1, 'rb') as obj:
                encrypted_data_b64 = obj.read().strip()
            
            # Decrypt using AES-256
            decrypted_bytes = decrypt_aes256(encrypted_data_b64, key_bytes)
            files = decrypted_bytes.decode('utf-8', errors='ignore')
            

            context={
                'view' : E,
                'view1' : files
            }
        else:
            messages.error(request, "key Does Not Match")
    

    return render (request, './user/dami.html', context=context)

@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def token (request):
    try:
        user_email = request.session.get("email")
        if not user_email:
            return redirect("home")
        data = User_Register.objects.get(user_email=user_email)
        data2 = 'null'
        try:
            data1 = Request_Token.objects.get(user_email=user_email)
            data2 = data1.request_token
        except :
            pass
    except Exception as e:
        print(f"Error in token: {e}")
        return redirect("home")

    return render (request, './user/token.html', {'view_user' : data, 'view1': data2})

@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def request(request, name, email):
    try:
        user_name = name
        user_email = email
        request_status = "Pending"

        Token = Request_Token.objects.create(user_name = user_name, user_email = user_email, request_token = request_status)
        Token.save()
    except Exception as e:
        print(f"Error in request: {e}")
    return redirect("token")

def search(request):
    try:
        user_email = request.session.get("email")
        if not user_email:
            return redirect("home")
        data = User_Register.objects.get(user_email=user_email)
        try:
            Request_Token.objects.get(user_email=user_email)
        except:
            messages.error(request, "You Have No Token, So Please Request")
            return redirect("token")

        data2 = Request_Token.objects.get(user_email=user_email) 
        data3 = data2.post_token
        data5 = data2.request_token

        if data3 == "Pending":
            if request.method == "POST" :
                token_val = request.POST['token']
                if data5 == token_val:
                    data2.post_token = token_val
                    data2.save()
                    return redirect("search")
                else:
                    messages.error(request, "Token Error")

        elif data3 == data5:
            data1 = Upload_file.objects.all()
            data4 = Request_file.objects.filter(request_mail=user_email)

            context = {
                'view_user' : data,
                'view1' : data1,
                'view2' : data4
            }
            return render (request, './user/search-file.html', context=context)
        else:
            messages.error(request, "Token Error")

    except Exception as e:
        print(f"Error in search: {e}")
        return redirect("home")

    return render (request, './user/search-file.html', {'view_user': data, 'data3': data3 if 'data3' in locals() else 'Pending'})

def req_files(request):
    try:
        user_email = request.session.get("email")
        if not user_email:
            return redirect("home")

        data1 = User_Register.objects.get(user_email=user_email)
        data = Request_file.objects.filter(request_mail=user_email)
        context={
            'view' : data,
            'view_user': data1
        }

    except Exception as e:
        print(f"Error in req_files: {e}")
        return redirect("home")

    return render (request, './user/request-files.html', context=context)

@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def file_request(request,id, email):
    try:
        req_obj = get_object_or_404(Upload_file, id=id)
        file_id = req_obj.id
        file_name =req_obj.file_name 
        file_type = req_obj.file_type
        file_size = req_obj.file_size
        user_id = req_obj.user_id
        file_location = req_obj.user_file
        key = req_obj.Key
        files = Request_file.objects.create(file_id=file_id, file_name=file_name, file_type=file_type, file_size=file_size, request_mail=email, user_id=user_id, Key = key, user_file = file_location)
        files.save()
    except Exception as e:
        print(f"Error in file_request: {e}")
    
    return redirect("req_files")

@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def action(request):
    try:
        user_email = request.session.get("email")
        if not user_email:
            return redirect("home")

        data = User_Register.objects.get(user_email=user_email)
        data1 = data.assign_id
        demo = Request_file.objects.filter(user_id = data1)

        context = {
            'view1' : demo,
            'view_user': data,
        }
    except Exception as e:
        print(f"Error in action: {e}")
        return redirect("home")
    return render (request, './user/action.html', context=context)

def accept(request,id):
    try:
        req_file_obj = get_object_or_404(Request_file, id=id)
        req_file_obj.status = "Accept"
        chars = 'abcdefghijklmnopqrstuvwxyz0123456789'
        demo = get_random_string(10, chars)
        req_file_obj.screat_key = demo
        key = req_file_obj.Key
        email = req_file_obj.request_mail
        req_file_obj.save(update_fields =['status', 'screat_key'])
        req_file_obj.save()
        email_msg = EmailMessage('Subject',f'Hello {email},\nHere Your Key Details:\nYour Key : {key}\nScreate Key : {demo}', to=[ email ])
        email_msg.send()
    except Exception as e:
        print(f"Error in accept: {e}")
    return redirect("action")

@cache_control(no_cache=True, must_revalidate=True, no_store=True)
def profile(request):
    try:
        user_email = request.session.get("email")
        if not user_email:
            return redirect("home")
        data = User_Register.objects.get(user_email=user_email)
    except Exception as e:
        print(f"Error in profile: {e}")
        return redirect("home")
    return render (request, './user/profile.html', {'view_user' : data})
