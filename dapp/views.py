from django.shortcuts import render,redirect
from django.contrib import admin
from django.urls import path
from django.http import HttpResponse
from .models import Room,Topic,Message,User,UserRelationship
from .forms import RoomForm,UserForm,MyUserCreationFrom
from django.db.models import Q
from django.contrib import messages
from django.contrib.auth import authenticate,login,logout
from django.contrib.auth.decorators import login_required




def home(request):
    q=request.GET.get('q')if request.GET.get('q')!=None else""
    rooms=Room.objects.filter(
        Q(topic__name__icontains=q)|
        Q(name__icontains=q)|
        Q(description__icontains=q)
       )[0:2]
    topics=Topic.objects.all()[0:5]
    room_count=rooms.count()
    room_messages=Message.objects.filter(Q(room__topic__name__icontains=q))[0:3]
    context={'rooms':rooms,'topics':topics,'room_count':room_count,'room_messages':room_messages} 
    return render(request,'dapp/home.html',context)

def room(request,pk): 
    room=Room.objects.get(id=pk)
    context={'room':room} 
    return render(request,'dapp/room.html',context) 
@login_required(login_url='/login') 
def createRoom(request):
    form=RoomForm()
    topics=Topic.objects.all()
    if request.method=='POST':
        topic_name=request.POST.get('topic')
        topic,created= Topic.objects.get_or_create(name=topic_name)
        Room.objects.create(
            host=request.user,
            topic=topic,
            name=request.POST.get('name'),
            description=request.POST.get('description'),
        )
        return redirect('home')
    
        
    context={'form':form,'topics':topics,'room':room}
    return render(request,'dapp/room_form.html',context)
@login_required(login_url='/login') 
def updateRoom(request,pk): 
    room=Room.objects.get(id=pk) 
    form=RoomForm(instance=room) 
    topics=Topic.objects.all()
    if request.user!=room.host:
        return HttpResponse("You are not allowed here")
    if request.method == 'POST': 
         topic_name=request.POST.get('topic')
         topic,created=Topic.objects.get_or_create(name=topic_name)
         room.name=request.POST.get('name')
         room.topic=topic
         room.description=request.POST.get('description')
         room.save()
         return redirect('home')
         
    context={'form':form,'topics':topics,'room':room} 
    return render(request,'dapp/room_form.html',context)
def deleteRoom(request,pk):
    room=Room.objects.get(id=pk)
    if request.method=='POST':
        room.delete()
        return redirect('home')
    return render(request,'dapp/delete.html',{'obj':room})


def loginPage(request):
    page='login'
    if request.user.is_authenticated:
        return redirect('home')
    if request.method=='POST':
        email=request.POST.get('email').lower()
    
        password=request.POST.get('password')
        try:
            user=User.objects.get(email=email)
        except:
            messages.error(request,"User does not exist")
        user=authenticate(request,email=email,password=password)    
        if user is not None:
            login(request,user)
            return redirect('home')
        else:
            messages.error(request,"User does not exist")
    context={'page':page}
    return render(request,'dapp/login_register.html',context)         
def logoutUser(request):
    logout(request)
    return redirect('home')
def registerPage(request):
    form=MyUserCreationFrom()
    if request.method=="POST":
        form=MyUserCreationFrom(request.POST)
        if form.is_valid():
            user=form.save(commit=False)
            user.username=user.username.lower()
            user.save()
            UserRelationship.objects.create(user=user)
            login(request, user)
            return redirect('home')
            
        else:
            messages.error(request,'An error occured during registration')
    return render(request,'dapp/login_register.html',{'form':form})    
def room(request,pk):
    room=Room.objects.get(id=pk)
    room_messages=room.message_set.all().order_by('-created')
    participants=room.participants.all()
    if request.method=='POST':
        message=Message.objects.create(
            user=request.user,
            room=room,
            body=request.POST.get('body')
        )
        room.participants.add(request.user)
        return redirect('room',pk=room.id)
    context={'room':room,'room_messages':room_messages,'participants': participants}
    return render(request,'dapp/room.html',context)
def deleteMessage(request,pk):
    message=Message.objects.get(id=pk)
    if request.user!=message.user:
        return HttpResponse("You are not allowed here")
    if request.method == 'POST':
        message.delete()
        return redirect('home')
    return render(request,'dapp/delete.html',{'obj':message})
def userProfile(request,pk):
    user=User.objects.get(id=pk)
    rooms=user.room_set.all()
    room_messages=user.message_set.all()
    topics=Topic.objects.all()
    relationship, created = UserRelationship.objects.get_or_create(user=user)
    
    followers = relationship.followers.all()
    is_following = request.user in followers
    
    context={'user':user,'rooms':rooms,'room_messages':room_messages,'topics':topics,'followers':followers,'is_following':is_following}
    return render(request,'dapp/profile.html',context)


@login_required(login_url='/login')
def followUser(request, pk):
    target_user = User.objects.get(id=pk)
    target_relationship = target_user.relationship
    target_relationship.followers.add(request.user)
    return redirect('user-profile', pk=pk)

@login_required(login_url='/login')
def unfollowUser(request, pk):
    target_user = User.objects.get(id=pk)
    target_relationship = target_user.relationship
    target_relationship.followers.remove(request.user)
    return redirect('user-profile', pk=pk)
@login_required(login_url='login')
def updateUser(request):
    user=request.user
    form=UserForm(instance=user)
    if request.method == 'POST':
        form=UserForm(request.POST, request.FILES,instance=user)
        if form.is_valid():
            form.save()
            return redirect('user-profile', pk=user.id)
    return render(request,'dapp/update-user.html',{'form':form})
def topicsPage(request):
    q = request.GET.get('q') if request.GET.get('q') is not None else ""
    topics=Topic.objects.filter(name__icontains=q)
    return render(request,'dapp/topics.html',{'topics':topics})
def activityPage(request):
    room_messages=Message.objects.all()

    return render (request, 'dapp/activity.html',{'room_messages':room_messages})

