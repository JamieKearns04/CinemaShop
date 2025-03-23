from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView, DetailView, TemplateView
from .forms import CustomUserCreationForm, MovieForm, ShowingForm
from .models import Profile , Movie
from movies.models import Showing
from django.contrib.auth import login
from django.contrib.auth.models import Group
from django.shortcuts import redirect, get_object_or_404 ,render
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.decorators import login_required
# Create your views here.

class SignUpView(CreateView):
    form_class = CustomUserCreationForm
    success_url = reverse_lazy('login')
    template_name = 'registration/signup.html'
    
    def form_valid(self, form):
        response = super().form_valid(form)
        customer_group, created = Group.objects.get_or_create(name='Customer')
        self.object.groups.add(customer_group)
        login(self.request, self.object)

        Profile.objects.create(user=self.object)
        return redirect('accounts:edit_profile', pk=self.object.pk)
    
class ProfileEditView(LoginRequiredMixin, UpdateView):
    model = Profile
    template_name = 'registration/edit_profile.html'
    fields = ['f_name', 'l_name', 'gender', 'fav_movie']
    
    def get_object(self, queryset=None):
        return get_object_or_404(Profile, user=self.request.user)
    
class ProfilePageView(DetailView):
    model = Profile
    template_name = 'registration/user_profile.html'
    
class ManagerDashBoardView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = 'manager/manager_dashboard.html'
    
    def test_func(self):
        return self.request.user.groups.filter(name='Manager').exists()
    
    def handle_no_permission(self):
        return redirect('/')

    def get(self, request, *args, **kwargs):
        movie_form = MovieForm()
        showing_form = ShowingForm()
        movies = Movie.objects.all()
        showings = Showing.objects.all()
        return render(request, self.template_name, {
            'movie_form': movie_form,
            'showing_form': showing_form,
            'movies': movies,
            'showings': showings
        })

    def post(self, request, *args, **kwargs):
        movie_form = MovieForm(request.POST, request.FILES)
        showing_form = ShowingForm(request.POST)

        if 'create_movie' in request.POST and movie_form.is_valid():
            movie_form.save()
            return redirect('accounts:manager_dashboard')

        if 'create_showing' in request.POST and showing_form.is_valid():
            showing_form.save()
            return redirect('accounts:manager_dashboard')
        
        if 'delete_movie' in request.POST:
            movie_id = request.POST.get('movie_id')
            movie = get_object_or_404(Movie, id=movie_id)
            movie.delete()
            return redirect('accounts:manager_dashboard')

        if 'delete_showing' in request.POST:
            showing_id = request.POST.get('showing_id')
            showing = get_object_or_404(Showing, id=showing_id)
            showing.delete()
            return redirect('accounts:manager_dashboard')

        movies = Movie.objects.all()
        showings = Showing.objects.all()
        return render(request, self.template_name, {
            'movie_form': movie_form,
            'showing_form': showing_form,
            'movies': movies,
            'showings': showings
        })