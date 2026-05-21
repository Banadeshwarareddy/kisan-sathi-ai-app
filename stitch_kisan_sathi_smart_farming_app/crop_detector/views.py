from django.shortcuts import render
from django.contrib.auth.decorators import login_required

@login_required(login_url='accounts:login')
def detector_home(request):
    context = {'active_page': 'crop_detector'}
    return render(request, 'crop_detector/home.html', context)
