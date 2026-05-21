from django.shortcuts import render
from django.contrib.auth.decorators import login_required

@login_required(login_url='accounts:login')
def analyzer_home(request):
    context = {'active_page': 'soil_analyzer'}
    return render(request, 'soil_analyzer/home.html', context)
