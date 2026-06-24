from django.shortcuts import render

def home_view(request):
    return render(request, 'home.html')


def portal_select(request):
    return render(request, 'portal_select.html')  # This targets your templates/portal_select.html


def home(request):
    return render(request, 'home.html')