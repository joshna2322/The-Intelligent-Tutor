from django.shortcuts import render, get_object_or_404
from django.contrib.auth.models import User
from Admin.models import Intelligent
from django.http import HttpResponseRedirect
from django.contrib import messages
from django.contrib.auth import logout
from .models import Course
from .forms import CourseForm
from django.forms import modelformset_factory
from django.contrib.auth.hashers import check_password, make_password
from django.contrib import messages
from django.shortcuts import render, redirect
from Admin.models import *
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import NearestNeighbors
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
from urllib.parse import urlencode
from django.contrib.auth.decorators import login_required
from .forms import PaymentForm
from django.http import HttpResponseBadRequest
import logging


# Create your views here.
#index
def index(request):
    return render(request, 'index.html')
#about
def about(request):
    return render(request, 'about.html')
#register
def register(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        number = request.POST.get('number')
        password = request.POST.get('password')
        c_password = request.POST.get('c_password')
        print(name, email, number, password, c_password)
    
        if password == c_password:
            if Intelligent.objects.filter(email=email).exists():
                messages.error(request, 'This email is already registered.')
                return render(request, 'register.html')

            intelligent = Intelligent(name = name, email = email, number=number, password=password)
            intelligent.save()

            # Intelligent profile will be created automatically via the signal
            messages.success(request, 'Registration successful! Please log in.')
            return render(request, 'login.html')
        else:
            messages.error(request, 'Passwords do not match!')
            return render(request, 'register.html')
    return render(request, 'register.html')
#login
def login(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        if email == 'admin@gmail.com' and password == 'admin':
            
            return render(request, 'admin.html')
        
        user = Intelligent.objects.filter(email=email).first()
        if user:
            # Validate password
            if user.password == password:
                
                request.session['useremail'] = email
                
                return render(request, 'home.html')
            else:
                messages.error(request, "Password is incorrect.")
                return render(request, 'login.html')
        else:
            messages.error(request, "User with this email does not exist.")
            return render(request, 'login.html')

    return render(request, 'login.html')

#logout
def custom_logout(request):
    logout(request)
    return render(request, 'index.html')


#change Password
def change_password(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        current_password = request.POST.get('current_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

      
        user = Intelligent.objects.get(email=email)

       
        if new_password != confirm_password:
            messages.error(request, "New passwords do not match.")
            return render(request, 'change_password.html')

        
        try:
            user = Intelligent.objects.get(email=email)


            if user.password == current_password:
                user.password = new_password
                user.save()
            else:
                messages.error(request, "your current Password is inncorrect")
                return render(request, 'change_password.html')
        except:
            messages.error(request, "Email address does not exist.")
            return render(request, 'change_password.html')
        messages.success(request, "Your password has been updated successfully.")
        return redirect('login')

    return render(request, 'change_password.html')





#admin module
#admin Home
def admin(request):
    
    return render(request, 'admin.html')
#admin add Courses
def add_course(request):
    if request.method == "POST":
        cname = request.POST.get('cname')
        cid = request.POST.get('cid')
        cost = request.POST.get('cost')
        duration = request.POST.get('duration')
        startDate = request.POST.get('startDate')
        endDate = request.POST.get('endDate')
        print(cname, cid, cost, duration, startDate, endDate)
        query1 = Course(cname=cname, cid=cid, cost=cost, duration=duration, startDate=startDate, endDate=endDate)
        query1.save()
    return render(request, 'add_course.html')
#admin View Courses
def view_course(request):
    courses = Course.objects.all()
    return render(request, 'view_course.html', {'courses': courses})
#admin update course
def update_course(request, cid):
   
    course = get_object_or_404(Course, cid=cid)
    if request.method == 'POST':
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            messages.success(request, "Course updated successfully.")
            return redirect('view_course')
    else:
        form = CourseForm(instance=course)
    return render(request, 'update_course.html', {'form': form, 'course': course})
# admin update course
def delete_course(request, id):
    d = Course.objects.get(id=id)
    d.delete()
    return redirect("view_course")
#admin Add Quiz   
def add_quiz(request):
    if request.method == 'POST':
        quiz_name = request.POST.get('quiz_name')
        
        # Create a Category instance
        quiz = Category.objects.create(category_name=quiz_name)  # Fixed attribute name

        question_count = 1
        while f'question_text_{question_count}' in request.POST:
            question_text = request.POST.get(f'question_text_{question_count}')
            
            # Create a Question1 instance associated with the created quiz
            question = Question1.objects.create(category=quiz, question=question_text)

            # Loop through options (1 to 4)
            for option_num in range(1, 5):
                option_text = request.POST.get(f'option_text_{question_count}_{option_num}')
                is_correct = request.POST.get(f'correct_option_{question_count}') == str(option_num)
                
                if option_text:
                    # Create an Answer instance for each option
                    Answer.objects.create(
                        question=question,
                        answer=option_text,  # Ensure the field name matches the model
                        is_correct=is_correct
                    )

            question_count += 1

        return redirect('add_quiz')  # Redirect after form submission to clear form data

    return render(request, 'add_quiz.html')

#admin view student quiz results
def view_results(request):
    
    results = QuizResult.objects.all()

    return render(request, 'view_results.html', {
        'results': results,
    })

#admin view student Payment Details
def view_payment(request):
    result = Payment.objects.all()
    return render(request, 'view_payment.html', {'result':result})







#student module
#student home
def home(request):
    useremail=request.session['useremail']
    return render(request, 'home.html')
#course Recommendation
def recommend(request):
    if request.method == 'POST':
        gender = request.POST.get('gender')
        average = request.POST.get('average')
        attempts = request.POST.get('attempts')
        rating = request.POST.get('rating')
        print(gender, average, attempts, rating)
        
        file_path =  ( r'Admin/Dataset/CourseRecommendationdata.csv')
        df = pd.read_csv(file_path)

         # Preprocessing
        df['AverageScore'] = df[['AssignmentOneCurrentScore', 'AssignmentTwoCurrentScore', 'AssignmentThreeCurrentScore']].mean(axis=1)
        df['TotalAttempts'] = df[['AssignmentOneAttempt', 'AssignmentTwoAttempt', 'AssignmentThreeAttempt']].sum(axis=1)
        df.drop(columns=[
            'AssignmentOneAttempt', 'AssignmentTwoAttempt', 'AssignmentThreeAttempt',
            'Student ID', 'AssignmentOneCurrentScore', 'AssignmentTwoCurrentScore', 'AssignmentThreeCurrentScore'
        ], inplace=True)

        # TF-IDF Vectorization
        tfidf_vectorizer = TfidfVectorizer(stop_words='english')
        tfidf_matrix = tfidf_vectorizer.fit_transform(df['Course'])

        # Scaling numerical features
        scaler = StandardScaler()
        scaled_features = scaler.fit_transform(df[['Gender', 'Rating', 'AverageScore', 'TotalAttempts']])

        # Combine numerical and TF-IDF features
        combined_features = np.hstack((scaled_features, tfidf_matrix.toarray()))

        # Fit KNN model
        knn = NearestNeighbors(n_neighbors=10, algorithm='auto').fit(combined_features)

        # New student's features
        new_student_features = np.array([gender, rating, average, attempts]).reshape(1, -1)
        new_student_features_scaled = scaler.transform(new_student_features)

        # Zero vector for TF-IDF (as we don't have a new course description)
        tfidf_zero_vector = np.zeros(tfidf_matrix.shape[1])

        # Combine new student's scaled numerical features with zero TF-IDF vector
        new_student_combined_features = np.hstack((new_student_features_scaled, tfidf_zero_vector.reshape(1, -1)))

        # Finding nearest neighbors
        distances, indices = knn.kneighbors(new_student_combined_features)

        # Extract recommended courses
        recommended_courses = df.iloc[indices[0]]['Course'].values

        # Convert recommended courses to a list of strings and URL encode them
        recommended_courses_list = list(recommended_courses)  # Convert to list
        return render(request, 'result.html', {'recommended_courses': recommended_courses_list})
    return render(request, 'recommend.html')

# recommendation result page
def result(request):
     recommended_courses = request.GET.get('recommended_courses', '').split(',')
     return render(request, 'result.html', {'recommended_courses': recommended_courses})



# view quiz
def get_quiz(request):
    useremail = request.session['useremail']
    print("useremailsession:", useremail)
    categories = Category.objects.all()  # Fetch all categories created by the admin
    selected_quiz = None
    questions_with_answers = []
    result = None

    # Handle POST request
    if request.method == 'POST':
       
        if 'quiz_id' in request.POST:
            
            # User has selected a quiz to view
            quiz_id = request.POST.get('quiz_id')
            selected_quiz = get_object_or_404(Category, id=quiz_id)
            questions = selected_quiz.questions.all()  # Access questions with the correct related name
           
            for question in questions:
                answers = question.question_answer.all()  # Fetch answers related to the question
                questions_with_answers.append({'question': question, 'answers': answers})

        else:
            # User is submitting quiz answers for validation
            selected_quiz_id = request.POST.get('selected_quiz_id')
            
            try:
                selected_quiz = Category.objects.get(id=selected_quiz_id)
            except Category.DoesNotExist:
                return HttpResponseBadRequest("Quiz not found.")

            questions = selected_quiz.questions.all()

            correct_answers = 0
            total_questions = questions.count()

            for question in questions:
                selected_answer_id = request.POST.get(f'question_{question.id}')
                if selected_answer_id:
                    try:
                        answer = Answer.objects.get(id=selected_answer_id)
                        if answer.is_correct:
                            correct_answers += 1
                    except Answer.DoesNotExist:
                        continue
            try:
                # Fetch the Intelligent instance based on the useremail
                student_instance = Intelligent.objects.get(email=useremail)
            except Intelligent.DoesNotExist:
                return HttpResponseBadRequest(f"User with email {useremail} not found.")
            

            savedata=QuizResult(
            student= student_instance,
            quiz=selected_quiz,
            correct_answers=correct_answers,
            total_questions=total_questions
            )
            savedata.save()

            result = {
                'correct': correct_answers,
                'total': total_questions,
            }

    return render(request, 'get_quiz.html', {
        'categories': categories,
        'selected_quiz': selected_quiz,
        'questions_with_answers': questions_with_answers,
        'result': result,
    }
    )

#view courses details
def courses(request):
    courses = Course.objects.all()
    return render(request, 'courses.html', {'courses':courses})

# payment page for course
def payment(request, cid):
    useremail = request.session['useremail']
    course = get_object_or_404(Course, cid=cid)
    
    result_message = ''

    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')
        card_number = request.POST.get('card_number')
        cvv = request.POST.get('cvv')
        card_expiry = request.POST.get('card_expiry')
        print(payment_method, cvv, card_number, card_expiry)
      
        #intelligent_profile = request.user.intelligent
        try:
                # Fetch the Intelligent instance based on the useremail
            student_instance = Intelligent.objects.get(email=useremail)
        except Intelligent.DoesNotExist:
            return HttpResponseBadRequest(f"User with email {useremail} not found.")
            
        payment = Payment(
            user= student_instance,  # Assuming the user has an associated Intelligent profile
            course=course,
            payment_method=payment_method,
            card_number=card_number,  # Store the card number (could mask it for security)
            cvv=cvv,  # Optional: CVV
            card_expiry=card_expiry,  # Expiry date
            status='completed',  # You could change this to 'pending' if you're using a payment gateway
        )
        payment.save()
        result_message = "Your Payment was Successfully Completed"
    return render(request, 'payment.html', {'course': course, 'result_message':result_message})

