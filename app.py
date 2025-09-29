"""
Naukri Sathi - Complete Career Recommendation Platform
Run: python app.py
Access: http://localhost:5000

Login Credentials:
Student: rahul@example.com / password123
Admin: admin@gov.in / admin123
"""

from flask import Flask, render_template_string, request, redirect, url_for, session, flash
from functools import wraps

app = Flask(__name__)
app.secret_key = 'naukri-sathi-secret-key-2025'

# ==================== MOCK DATABASE ====================

USERS = {
    'rahul@example.com': {
        'id': 1, 'name': 'Rahul Kumar', 'email': 'rahul@example.com',
        'password': 'password123', 'role': 'student',
        'skills': ['Python', 'Machine Learning', 'Flask', 'SQL'],
        'education': 'B.Tech Computer Science', 'college': 'IIT Delhi',
        'experience': '1 year', 'resume_uploaded': True, 'ats_score': 78,
        'applications': 12, 'interviews': 3, 'courses_completed': 5,
        'profile_completed': False, 'age': None, 'sex': None, 'location': None, 'ctc': None
    },
    'admin@gov.in': {
        'id': 2, 'name': 'Admin User', 'email': 'admin@gov.in',
        'password': 'admin123', 'role': 'admin'
    }
}

JOBS = [
    {'id': 1, 'title': 'Python Developer Intern', 'company': 'Tech Mahindra', 'logo': '🏢',
     'type': 'Internship', 'category': 'Private', 'location': 'Bangalore', 'mode': 'Hybrid',
     'stipend': '₹15,000/month', 'duration': '6 months', 'applicants': 234,
     'skills': ['Python', 'Django', 'REST API'], 'match_score': 92, 'rating': 4.2},
    {'id': 2, 'title': 'Data Science Trainee', 'company': 'Infosys', 'logo': '💼',
     'type': 'Internship', 'category': 'Private', 'location': 'Hyderabad', 'mode': 'On-site',
     'stipend': '₹18,000/month', 'duration': '3 months', 'applicants': 456,
     'skills': ['Python', 'ML', 'Pandas'], 'match_score': 88, 'rating': 4.5},
    {'id': 3, 'title': 'Software Engineer', 'company': 'ISRO', 'logo': '🚀',
     'type': 'Job', 'category': 'Government', 'location': 'Thiruvananthapuram', 'mode': 'On-site',
     'stipend': '₹56,000/month', 'duration': 'Full-time', 'applicants': 1234,
     'skills': ['C++', 'Embedded Systems'], 'match_score': 75, 'rating': 4.8},
    {'id': 4, 'title': 'Frontend Developer', 'company': 'Flipkart', 'logo': '🛒',
     'type': 'Job', 'category': 'Private', 'location': 'Bangalore', 'mode': 'Remote',
     'stipend': '₹8-12 LPA', 'duration': 'Full-time', 'applicants': 567,
     'skills': ['React', 'JavaScript', 'CSS'], 'match_score': 82, 'rating': 4.3},
    {'id': 5, 'title': 'ML Research Intern', 'company': 'Google USA', 'logo': '🌐',
     'type': 'Internship', 'category': 'International', 'location': 'Mountain View', 'mode': 'On-site',
     'stipend': '$7,000/month', 'duration': '12 weeks', 'applicants': 2345,
     'skills': ['ML', 'Python', 'TensorFlow'], 'match_score': 95, 'rating': 4.9}
]

GOVT_SCHEMES = [
    {'name': 'PM Internship Scheme', 'ministry': 'Corporate Affairs',
     'description': '1.25L opportunities across 500+ companies', 'icon': '🎓',
     'benefits': '₹5,000 stipend, Industry exposure, Certificate', 'deadline': '2025-10-31', 'status': 'Active'},
    {'name': 'Skill India Digital', 'ministry': 'Skill Development',
     'description': 'Free online courses and certifications', 'icon': '💻',
     'benefits': 'Free courses, Govt certification, Job assistance', 'deadline': 'Ongoing', 'status': 'Active'},
    {'name': 'National Apprenticeship', 'ministry': 'Education',
     'description': 'Apprenticeship training programs', 'icon': '🏭',
     'benefits': 'Stipend support, Training, Placement', 'deadline': '2025-12-31', 'status': 'Active'}
]

COURSES = [
    {'title': 'Python Bootcamp', 'platform': 'Udemy', 'duration': '40h', 'price': 'Free',
     'rating': 4.6, 'icon': '🐍', 'skills': ['Python', 'OOP']},
    {'title': 'Machine Learning A-Z', 'platform': 'Coursera', 'duration': '60h', 'price': '₹3,999',
     'rating': 4.8, 'icon': '🤖', 'skills': ['ML', 'Python']},
    {'title': 'React Complete Guide', 'platform': 'Udemy', 'duration': '50h', 'price': 'Free',
     'rating': 4.7, 'icon': '⚛️', 'skills': ['React', 'JS']}
]

SKILL_GAPS = [
    {'skill': 'Docker', 'current': 0, 'required': 80, 'importance': 'High', 'priority': 1},
    {'skill': 'AWS', 'current': 30, 'required': 80, 'importance': 'High', 'priority': 2},
    {'skill': 'React', 'current': 50, 'required': 85, 'importance': 'Medium', 'priority': 3}
]

SUCCESS_STORIES = [
    {'name': 'Amit Verma', 'from': 'Tier-3 College', 'company': 'Google', 'icon': '👨‍💻',
     'position': 'SDE', 'salary': '₹25L', 'story': 'Started with PM Internship, got placed at Google'},
    {'name': 'Sneha Patel', 'from': 'Govt College', 'company': 'Microsoft', 'icon': '👩‍💻',
     'position': 'Data Analyst', 'salary': '₹18L', 'story': 'Upskilled through platform courses'}
]

INTERVIEW_PREP = {
    'Tech Mahindra': {
        'difficulty': 'Medium', 'rounds': '3-4 rounds', 'rating': 4.2,
        'process': ['HR Round', 'Technical Round 1', 'Technical Round 2', 'Manager Round'],
        'tech_questions': ['Python basics', 'OOP concepts', 'SQL queries', 'DSA problems'],
        'hr_questions': ['Tell about yourself', 'Why Tech Mahindra?', 'Strengths/Weaknesses'],
        'tips': ['Focus on Python', 'Practice DSA', 'Know company products', 'Be confident']
    }
}

GAMIFICATION = {
    'level': 5, 'xp': 2450, 'xp_next': 3000, 'rank': 23, 'total_users': 1250,
    'badges': [
        {'name': 'Resume Master', 'desc': 'Uploaded optimized resume', 'icon': '📄', 'earned': True},
        {'name': 'Quick Learner', 'desc': 'Completed 5 courses', 'icon': '📚', 'earned': True},
        {'name': 'Interview Ace', 'desc': 'Attended 3 interviews', 'icon': '🎯', 'earned': True},
        {'name': 'Skill Builder', 'desc': 'Learned 10 skills', 'icon': '⚡', 'earned': True},
        {'name': 'Network Pro', 'desc': 'Connected with 50 professionals', 'icon': '🤝', 'earned': False},
        {'name': 'Job Hunter', 'desc': 'Applied to 20 positions', 'icon': '🔍', 'earned': False},
        {'name': 'Profile Complete', 'desc': 'Completed profile details', 'icon': '✅', 'earned': False},
        {'name': 'First Application', 'desc': 'Applied to first job', 'icon': '🎯', 'earned': False}
    ],
    'achievements': [
        {'title': 'Applications Sent', 'count': 12, 'target': 20, 'icon': '📨'},
        {'title': 'Courses Completed', 'count': 5, 'target': 10, 'icon': '✅'},
        {'title': 'Interviews Attended', 'count': 3, 'target': 5, 'icon': '💼'},
        {'title': 'Skills Mastered', 'count': 4, 'target': 10, 'icon': '🎓'}
    ]
}

WEEKLY_REPORT = {
    'week': 'Sep 22-28, 2025',
    'stats': {'applications': 5, 'responses': 2, 'interviews': 1, 'hours': 12},
    'suggestions': [
        'Apply to 3 more positions this week',
        'Complete "Advanced Python" course',
        'Update your GitHub profile',
        'Practice DSA problems daily'
    ]
}

INTERNSHIP_BROWSER = [
    {'id': 101, 'title': 'Content Writer Intern', 'company': 'Zomato', 'stipend': '₹8,000/month',
     'location': 'Delhi', 'duration': '3 months', 'easy_apply': True, 'icon': '✍️'},
    {'id': 102, 'title': 'Marketing Intern', 'company': 'Paytm', 'stipend': '₹12,000/month',
     'location': 'Noida', 'duration': '6 months', 'easy_apply': True, 'icon': '📊'},
    {'id': 103, 'title': 'Graphic Design Intern', 'company': 'Byju\'s', 'stipend': '₹10,000/month',
     'location': 'Bangalore', 'duration': '4 months', 'easy_apply': True, 'icon': '🎨'},
    {'id': 104, 'title': 'Sales Intern', 'company': 'Flipkart', 'stipend': '₹15,000/month',
     'location': 'Mumbai', 'duration': '5 months', 'easy_apply': True, 'icon': '💼'},
    {'id': 105, 'title': 'HR Intern', 'company': 'TCS', 'stipend': '₹9,000/month',
     'location': 'Pune', 'duration': '3 months', 'easy_apply': True, 'icon': '👥'},
    {'id': 106, 'title': 'Social Media Intern', 'company': 'Swiggy', 'stipend': '₹11,000/month',
     'location': 'Delhi', 'duration': '4 months', 'easy_apply': True, 'icon': '📱'}
]

# Decorators
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_email' not in session:
            flash('Please login to continue', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_email' not in session or USERS.get(session['user_email'], {}).get('role') != 'admin':
            flash('Admin access required', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated

# Routes
@app.route('/')
def index():
    return render_template_string(INDEX_PAGE, internships=INTERNSHIP_BROWSER)

@app.route('/set-language/<lang>')
def set_language(lang):
    session['language'] = lang
    flash(f'Language changed successfully', 'success')
    return redirect(request.referrer or url_for('index'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = USERS.get(email)
        
        if user and user['password'] == password:
            session['user_email'] = email
            session['user_name'] = user['name']
            session['user_role'] = user['role']
            flash(f'Welcome back, {user["name"]}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials', 'danger')
    
    return render_template_string(LOGIN_PAGE)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if email in USERS:
            flash('Email already registered', 'danger')
        else:
            USERS[email] = {
                'id': len(USERS) + 1, 'name': name, 'email': email,
                'password': password, 'role': 'student', 'skills': [],
                'resume_uploaded': False, 'ats_score': 0, 'applications': 0,
                'interviews': 0, 'courses_completed': 0,
                'profile_completed': False, 'age': None, 'sex': None, 'location': None, 'ctc': None
            }
            flash('Registration successful! Please login', 'success')
            return redirect(url_for('login'))
    
    return render_template_string(REGISTER_PAGE)

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    user = USERS[session['user_email']]
    return render_template_string(DASHBOARD_PAGE, user=user, stats=GAMIFICATION, report=WEEKLY_REPORT)

@app.route('/profile-setup', methods=['GET', 'POST'])
@login_required
def profile_setup():
    user = USERS[session['user_email']]
    
    if request.method == 'POST':
        user['age'] = request.form.get('age')
        user['sex'] = request.form.get('sex')
        user['location'] = request.form.get('location')
        user['ctc'] = request.form.get('ctc')
        user['experience'] = request.form.get('experience')
        user['profile_completed'] = True
        
        GAMIFICATION['badges'][6]['earned'] = True
        GAMIFICATION['xp'] += 100
        
        flash('Profile completed successfully! +100 XP earned!', 'success')
        return redirect(url_for('ai_recommendations'))
    
    return render_template_string(PROFILE_SETUP_PAGE, user=user)

@app.route('/ai-recommendations')
@login_required
def ai_recommendations():
    user = USERS[session['user_email']]
    
    if not user.get('profile_completed'):
        flash('Please complete your profile first for AI recommendations', 'warning')
        return redirect(url_for('profile_setup'))
    
    predictions = generate_mock_predictions(user)
    return render_template_string(AI_RECOMMENDATIONS_PAGE, user=user, predictions=predictions)

def generate_mock_predictions(user):
    age = int(user.get('age', 25))
    location = user.get('location', 'Delhi')
    ctc = int(user.get('ctc', 0))
    
    predictions = {
        'job_match_probability': min(95, 60 + (age - 18) * 2 + (ctc // 100000) * 5),
        'salary_prediction': f"₹{ctc + 200000:,} - ₹{ctc + 500000:,}",
        'top_locations': [location, 'Bangalore', 'Mumbai', 'Pune'],
        'skill_recommendations': ['Docker', 'Kubernetes', 'AWS', 'React'],
        'interview_success_rate': min(90, 50 + (age - 18) * 3 + len(user.get('skills', [])) * 5),
        'career_growth': 'High' if ctc > 500000 else 'Medium' if ctc > 200000 else 'Good'
    }
    
    return predictions

@app.route('/recommendations')
@login_required
def recommendations():
    user = USERS[session['user_email']]
    category = request.args.get('category', 'all')
    
    filtered_jobs = JOBS
    if category != 'all':
        filtered_jobs = [j for j in JOBS if j['category'].lower() == category.lower()]
    
    return render_template_string(RECOMMENDATIONS_PAGE, jobs=filtered_jobs, user=user, category=category)

@app.route('/internship-browser')
def internship_browser():
    return render_template_string(INTERNSHIP_BROWSER_PAGE, internships=INTERNSHIP_BROWSER)

@app.route('/job/<int:job_id>')
@login_required
def job_details(job_id):
    job = next((j for j in JOBS if j['id'] == job_id), None)
    company_info = INTERVIEW_PREP.get(job['company'], {}) if job else {}
    return render_template_string(JOB_DETAILS_PAGE, job=job, company=company_info)

@app.route('/apply/<int:job_id>')
@login_required
def apply_job(job_id):
    user = USERS[session['user_email']]
    job = next((j for j in JOBS if j['id'] == job_id), None)
    
    if job:
        user['applications'] = user.get('applications', 0) + 1
        GAMIFICATION['xp'] += 50
        
        if user['applications'] == 1:
            GAMIFICATION['badges'][7]['earned'] = True
            flash(f'Application submitted! First Application badge earned! +50 XP', 'success')
        else:
            flash(f'Application submitted to {job["company"]}! +50 XP earned', 'success')
    
    return redirect(url_for('recommendations'))

@app.route('/ats-score')
@login_required
def ats_score():
    user = USERS[session['user_email']]
    return render_template_string(ATS_SCORE_PAGE, user=user, gaps=SKILL_GAPS)

@app.route('/interview-prep')
@login_required
def interview_prep():
    return render_template_string(INTERVIEW_PREP_PAGE, companies=INTERVIEW_PREP)

@app.route('/skill-gap')
@login_required
def skill_gap():
    return render_template_string(SKILL_GAP_PAGE, gaps=SKILL_GAPS, courses=COURSES)

@app.route('/govt-schemes')
@login_required
def govt_schemes():
    return render_template_string(GOVT_SCHEMES_PAGE, schemes=GOVT_SCHEMES)

@app.route('/success-stories')
@login_required
def success_stories():
    return render_template_string(SUCCESS_STORIES_PAGE, stories=SUCCESS_STORIES)

@app.route('/profile')
@login_required
def profile():
    user = USERS[session['user_email']]
    return render_template_string(PROFILE_PAGE, user=user)

@app.route('/admin')
@admin_required
def admin_panel():
    stats = {
        'total_users': len(USERS),
        'total_jobs': len(JOBS),
        'total_applications': sum(j['applicants'] for j in JOBS),
        'active_schemes': len([s for s in GOVT_SCHEMES if s['status'] == 'Active'])
    }
    return render_template_string(ADMIN_PAGE, stats=stats, users=USERS, jobs=JOBS)

# HTML TEMPLATES

BASE_STYLE = """
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.6; color: #333; background: #f8f9fa; }
.container { max-width: 1200px; margin: 0 auto; padding: 20px; }
.language-selector { position: fixed; top: 60px; right: 20px; z-index: 1000; background: white; border-radius: 25px; padding: 10px 15px; box-shadow: 0 5px 15px rgba(0,0,0,0.1); }
.language-selector select { border: none; background: transparent; cursor: pointer; font-weight: 600; color: #FF6B00; padding: 5px 10px; font-size: 14px; }
.gov-strip { background: linear-gradient(90deg, #FF6B00, #FF8533); color: white; padding: 8px 0; font-size: 12px; text-align: center; }
.header { background: white; box-shadow: 0 2px 10px rgba(0,0,0,0.1); position: sticky; top: 0; z-index: 1000; }
.header-container { max-width: 1200px; margin: 0 auto; padding: 15px 20px; display: flex; justify-content: space-between; align-items: center; }
.logo { display: flex; align-items: center; gap: 15px; text-decoration: none; color: #2c3e50; }
.logo-icon { width: 50px; height: 50px; background: linear-gradient(45deg, #FF6B00, #FFD700); border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 24px; }
.logo h1 { font-size: 1.5rem; }
.nav-links { display: flex; gap: 15px; align-items: center; }
.nav-links a { text-decoration: none; color: #333; padding: 8px 16px; border-radius: 5px; font-weight: 500; transition: all 0.3s; }
.nav-links a:hover { background: #FF6B00; color: white; }
.btn { padding: 10px 20px; border: none; border-radius: 25px; font-weight: 600; cursor: pointer; text-decoration: none; display: inline-block; transition: all 0.3s; font-size: 0.95rem; }
.btn-primary { background: linear-gradient(45deg, #FF6B00, #FF8533); color: white; }
.btn-primary:hover { transform: translateY(-2px); box-shadow: 0 5px 15px rgba(255, 107, 0, 0.4); }
.btn-outline { background: transparent; color: #FF6B00; border: 2px solid #FF6B00; }
.btn-outline:hover { background: #FF6B00; color: white; }
.btn-success { background: #28a745; color: white; }
.btn-danger { background: #dc3545; color: white; }
.card { background: white; border-radius: 15px; padding: 25px; box-shadow: 0 5px 15px rgba(0,0,0,0.1); margin-bottom: 20px; transition: all 0.3s; }
.card:hover { transform: translateY(-5px); box-shadow: 0 10px 25px rgba(0,0,0,0.15); }
.card h2 { color: #2c3e50; margin-bottom: 15px; }
.card h3 { color: #FF6B00; margin-bottom: 10px; font-size: 1.3rem; }
.grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin: 20px 0; }
.grid-2 { grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); }
.grid-3 { grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); }
.grid-4 { grid-template-columns: repeat(4, 1fr); }
.alert { padding: 15px 20px; margin: 20px 0; border-radius: 8px; border-left: 4px solid; font-weight: 500; }
.alert-success { background: #d4edda; color: #155724; border-color: #28a745; }
.alert-danger { background: #f8d7da; color: #721c24; border-color: #dc3545; }
.alert-warning { background: #fff3cd; color: #856404; border-color: #ffc107; }
.alert-info { background: #d1ecf1; color: #0c5460; border-color: #17a2b8; }
.form-group { margin-bottom: 20px; }
.form-group label { display: block; margin-bottom: 5px; font-weight: 600; color: #2c3e50; }
.form-group input, .form-group select, .form-group textarea { width: 100%; padding: 12px 15px; border: 2px solid #ddd; border-radius: 8px; font-size: 1rem; transition: all 0.3s; }
.form-group input:focus, .form-group select:focus { outline: none; border-color: #FF6B00; box-shadow: 0 0 0 3px rgba(255, 107, 0, 0.1); }
.badge { display: inline-block; padding: 5px 12px; border-radius: 20px; font-size: 0.85rem; font-weight: 600; margin: 3px; }
.badge-success { background: #28a745; color: white; }
.badge-warning { background: #ffc107; color: #333; }
@keyframes slideIn { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
.animate { animation: slideIn 0.5s ease-out; }
@media (max-width: 768px) { .grid, .grid-2, .grid-3, .grid-4 { grid-template-columns: 1fr; } .header-container { flex-direction: column; gap: 15px; } .nav-links { flex-wrap: wrap; justify-content: center; } }
</style>
"""

INDEX_PAGE = BASE_STYLE + """
<style>
.hero { background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #FF6B00 100%); color: white; padding: 80px 20px; text-align: center; }
.hero h1 { font-size: 3rem; font-weight: 700; margin-bottom: 20px; }
.hero p { font-size: 1.3rem; margin-bottom: 30px; opacity: 0.95; }
.hero-stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; max-width: 1000px; margin: 40px auto 0; }
.hero-stat { background: rgba(255,255,255,0.1); backdrop-filter: blur(10px); padding: 25px; border-radius: 15px; border: 1px solid rgba(255,255,255,0.2); }
.hero-stat-number { font-size: 2.5rem; font-weight: 700; color: #FFD700; }
.india-map { width: 400px; height: 450px; margin: 40px auto; position: relative; }
.india-map svg { width: 100%; height: 100%; }
.map-dot { position: absolute; width: 12px; height: 12px; background: #FFD700; border-radius: 50%; animation: pulse 2s infinite; box-shadow: 0 0 0 0 rgba(255, 215, 0, 1); }
@keyframes pulse { 0% { transform: scale(1); box-shadow: 0 0 0 0 rgba(255, 215, 0, 0.7); } 50% { transform: scale(1.2); box-shadow: 0 0 0 10px rgba(255, 215, 0, 0); } 100% { transform: scale(1); box-shadow: 0 0 0 0 rgba(255, 215, 0, 0); } }
.internship-simple { background: #f8f9fa; padding: 15px; border-radius: 10px; margin-bottom: 15px; border-left: 4px solid #FF6B00; transition: all 0.3s; }
.internship-simple:hover { transform: translateX(5px); box-shadow: 0 3px 10px rgba(0,0,0,0.1); }
</style>

<div class="language-selector">
<select onchange="window.location.href='/set-language/' + this.value">
<option value="en">English</option>
<option value="hi">हिंदी</option>
<option value="bn">বাংলা</option>
<option value="te">తెలుగు</option>
<option value="mr">मराठी</option>
<option value="ta">தமிழ்</option>
</select>
</div>

<div class="gov-strip">Government of India Initiative | Ministry of Skill Development</div>

<header class="header">
<div class="header-container">
<a href="/" class="logo">
<div class="logo-icon">🎓</div>
<div><h1>Naukri Sathi</h1><small>Empowering India's Youth</small></div>
</a>
<nav class="nav-links">
<a href="/internship-browser">Browse Internships</a>
<a href="/login">Login</a>
<a href="/register" class="btn btn-primary">Get Started</a>
</nav>
</div>
</header>

<div class="hero">
<div class="container">
<h1>🇮🇳 Find Your Dream Job or Internship</h1>
<p>AI-Powered Career Platform for Every Indian Student</p>
<div style="margin: 30px 0;">
<a href="/register" class="btn btn-primary" style="font-size: 1.2rem; padding: 15px 40px; margin: 0 10px;">Start Your Journey</a>
<a href="/internship-browser" class="btn btn-outline" style="font-size: 1.2rem; padding: 15px 40px; margin: 0 10px;">Browse Internships</a>
</div>
<div class="hero-stats">
<div class="hero-stat"><div class="hero-stat-number">50,000+</div><div>Active Opportunities</div></div>
<div class="hero-stat"><div class="hero-stat-number">1.25L+</div><div>Govt Internships</div></div>
<div class="hero-stat"><div class="hero-stat-number">500+</div><div>Top Companies</div></div>
<div class="hero-stat"><div class="hero-stat-number">95%</div><div>Success Rate</div></div>
</div>
</div>
</div>

<div class="container">
<div style="text-align: center; margin: 50px 0;">
<h2 style="font-size: 2.5rem; color: #2c3e50;">🗺️ Opportunities Across India</h2>
<p style="font-size: 1.2rem; color: #666; margin: 15px 0;">Connecting talent from every corner of the nation</p>
<div class="india-map">
<svg viewBox="0 0 400 450" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 20px; padding: 20px;">
<path d="M200,50 L250,100 L280,150 L300,200 L290,250 L260,300 L220,350 L200,380 L180,350 L140,300 L110,250 L100,200 L120,150 L150,100 Z" fill="#FFD700" opacity="0.3" stroke="#FFD700" stroke-width="3"/>
<circle cx="200" cy="150" r="8" fill="#FF6B00" opacity="0.8"><animate attributeName="r" values="8;12;8" dur="2s" repeatCount="indefinite"/></circle>
<circle cx="250" cy="200" r="8" fill="#FF6B00" opacity="0.8"><animate attributeName="r" values="8;12;8" dur="2s" begin="0.3s" repeatCount="indefinite"/></circle>
<circle cx="150" cy="200" r="8" fill="#FF6B00" opacity="0.8"><animate attributeName="r" values="8;12;8" dur="2s" begin="0.6s" repeatCount="indefinite"/></circle>
<circle cx="200" cy="280" r="8" fill="#FF6B00" opacity="0.8"><animate attributeName="r" values="8;12;8" dur="2s" begin="0.9s" repeatCount="indefinite"/></circle>
<text x="200" y="30" text-anchor="middle" fill="white" font-size="18" font-weight="bold">Delhi</text>
<text x="250" y="180" text-anchor="start" fill="white" font-size="16">Bangalore</text>
<text x="100" y="180" text-anchor="end" fill="white" font-size="16">Mumbai</text>
<text x="200" y="310" text-anchor="middle" fill="white" font-size="16">Hyderabad</text>
</svg>
</div>
</div>

<h2 style="text-align: center; font-size: 2rem; margin: 40px 0;">🔥 Latest Internship Opportunities</h2>
<div class="grid-2">
{% for internship in internships %}
<div class="internship-simple">
<div style="display: flex; justify-content: space-between; align-items: start;">
<div>
<h3 style="color: #2c3e50; font-size: 1.2rem; margin-bottom: 5px;">{{ internship.icon }} {{ internship.title }}</h3>
<p style="color: #666; font-size: 0.95rem; margin: 5px 0;">{{ internship.company }}</p>
<p style="color: #FF6B00; font-weight: 600; margin: 5px 0;">{{ internship.stipend }}</p>
<p style="color: #888; font-size: 0.9rem;">📍 {{ internship.location }} • ⏱️ {{ internship.duration }}</p>
</div>
<div>
{% if internship.easy_apply %}
<span class="badge badge-success">Easy Apply</span>
{% endif %}
</div>
</div>
</div>
{% endfor %}
</div>
<div style="text-align: center; margin: 30px 0;">
<a href="/internship-browser" class="btn btn-primary">View All Internships</a>
</div>
</div>
"""

LOGIN_PAGE = BASE_STYLE + """
<div class="gov-strip">Government of India Initiative | Ministry of Skill Development</div>
<header class="header">
<div class="header-container">
<a href="/" class="logo"><div class="logo-icon">🎓</div><div><h1>Naukri Sathi</h1></div></a>
</div>
</header>

<div class="container" style="max-width: 500px; margin-top: 80px;">
<div class="card">
<h2 style="text-align: center; color: #FF6B00;">🔐 Login to Your Account</h2>
{% with messages = get_flashed_messages(with_categories=true) %}
{% if messages %}
{% for category, message in messages %}
<div class="alert alert-{{ category }}">{{ message }}</div>
{% endfor %}
{% endif %}
{% endwith %}
<form method="POST">
<div class="form-group">
<label>Email Address</label>
<input type="email" name="email" required placeholder="Enter your email">
</div>
<div class="form-group">
<label>Password</label>
<input type="password" name="password" required placeholder="Enter your password">
</div>
<button type="submit" class="btn btn-primary" style="width: 100%; padding: 15px;">Login</button>
</form>
<p style="text-align: center; margin-top: 20px;">Don't have an account? <a href="/register" style="color: #FF6B00; font-weight: 600;">Register here</a></p>
<div style="background: #f8f9fa; padding: 15px; border-radius: 8px; margin-top: 20px;">
<strong>Demo Credentials:</strong><br>
Student: rahul@example.com / password123<br>
Admin: admin@gov.in / admin123
</div>
</div>
</div>
"""

REGISTER_PAGE = BASE_STYLE + """
<div class="gov-strip">Government of India Initiative | Ministry of Skill Development</div>
<header class="header">
<div class="header-container">
<a href="/" class="logo"><div class="logo-icon">🎓</div><div><h1>Naukri Sathi</h1></div></a>
</div>
</header>

<div class="container" style="max-width: 500px; margin-top: 80px;">
<div class="card">
<h2 style="text-align: center; color: #FF6B00;">📝 Create Your Account</h2>
{% with messages = get_flashed_messages(with_categories=true) %}
{% if messages %}
{% for category, message in messages %}
<div class="alert alert-{{ category }}">{{ message }}</div>
{% endfor %}
{% endif %}
{% endwith %}
<form method="POST">
<div class="form-group">
<label>Full Name</label>
<input type="text" name="name" required placeholder="Enter your full name">
</div>
<div class="form-group">
<label>Email Address</label>
<input type="email" name="email" required placeholder="Enter your email">
</div>
<div class="form-group">
<label>Password</label>
<input type="password" name="password" required placeholder="Create a password">
</div>
<button type="submit" class="btn btn-primary" style="width: 100%; padding: 15px;">Register</button>
</form>
<p style="text-align: center; margin-top: 20px;">Already have an account? <a href="/login" style="color: #FF6B00; font-weight: 600;">Login here</a></p>
</div>
</div>
"""

DASHBOARD_PAGE = BASE_STYLE + """
<style>
.progress-bar { background: #e0e0e0; height: 25px; border-radius: 15px; overflow: hidden; position: relative; }
.progress-fill { background: linear-gradient(45deg, #FF6B00, #FFD700); height: 100%; transition: width 0.5s; display: flex; align-items: center; justify-content: center; color: white; font-weight: 600; font-size: 0.9rem; }
.stat-card { text-align: center; }
.stat-number { font-size: 2.5rem; font-weight: 700; color: #FF6B00; }
.badge-item { display: flex; align-items: center; gap: 15px; padding: 15px; background: #f8f9fa; border-radius: 10px; margin-bottom: 10px; }
.badge-icon { font-size: 2.5rem; }
.badge-earned { background: linear-gradient(135deg, #FFD700, #FFA500); }
.badge-locked { opacity: 0.4; filter: grayscale(100%); }
</style>

<div class="gov-strip">Government of India Initiative | Ministry of Skill Development</div>
<header class="header">
<div class="header-container">
<a href="/" class="logo"><div class="logo-icon">🎓</div><div><h1>Naukri Sathi</h1></div></a>
<nav class="nav-links">
<a href="/dashboard">Dashboard</a>
<a href="/recommendations">Jobs</a>
<a href="/profile">Profile</a>
<a href="/logout">Logout</a>
</nav>
</div>
</header>

<div class="container">
{% with messages = get_flashed_messages(with_categories=true) %}
{% if messages %}
{% for category, message in messages %}
<div class="alert alert-{{ category }} animate">{{ message }}</div>
{% endfor %}
{% endif %}
{% endwith %}

<h1 style="margin: 30px 0;">Welcome back, {{ user.name }}! 👋</h1>

<div class="grid-4">
<div class="card stat-card">
<div class="stat-number">{{ user.applications }}</div>
<div>Applications Sent</div>
</div>
<div class="card stat-card">
<div class="stat-number">{{ user.interviews }}</div>
<div>Interviews Scheduled</div>
</div>
<div class="card stat-card">
<div class="stat-number">{{ user.courses_completed }}</div>
<div>Courses Completed</div>
</div>
<div class="card stat-card">
<div class="stat-number">{{ user.ats_score }}</div>
<div>ATS Score</div>
</div>
</div>

<div class="grid-2">
<div class="card">
<h2>🎮 Your Progress</h2>
<div style="display: flex; justify-content: space-between; align-items: center; margin: 20px 0;">
<div><strong>Level {{ stats.level }}</strong></div>
<div><strong>Rank #{{ stats.rank }}/{{ stats.total_users }}</strong></div>
</div>
<div class="progress-bar">
<div class="progress-fill" style="width: {{ (stats.xp / stats.xp_next * 100)|int }}%;">{{ stats.xp }}/{{ stats.xp_next }} XP</div>
</div>
<p style="margin-top: 10px; color: #666;">{{ stats.xp_next - stats.xp }} XP to next level!</p>
</div>

<div class="card">
<h2>📊 Weekly Report</h2>
<p style="color: #666; margin-bottom: 15px;">{{ report.week }}</p>
<div class="grid-2">
<div><strong>Applications:</strong> {{ report.stats.applications }}</div>
<div><strong>Responses:</strong> {{ report.stats.responses }}</div>
<div><strong>Interviews:</strong> {{ report.stats.interviews }}</div>
<div><strong>Learning Hours:</strong> {{ report.stats.hours }}h</div>
</div>
</div>
</div>

<div class="card">
<h2>🏆 Your Badges</h2>
<div class="grid-2">
{% for badge in stats.badges %}
<div class="badge-item {% if badge.earned %}badge-earned{% else %}badge-locked{% endif %}">
<div class="badge-icon">{{ badge.icon }}</div>
<div>
<strong>{{ badge.name }}</strong>
<p style="color: #666; font-size: 0.9rem; margin: 0;">{{ badge.desc }}</p>
</div>
{% if badge.earned %}
<div style="margin-left: auto; color: #28a745; font-size: 1.5rem;">✓</div>
{% else %}
<div style="margin-left: auto; color: #ccc; font-size: 1.5rem;">🔒</div>
{% endif %}
</div>
{% endfor %}
</div>
</div>

<div class="card">
<h2>🎯 Achievements</h2>
<div class="grid-2">
{% for achievement in stats.achievements %}
<div>
<div style="display: flex; justify-content: space-between; margin-bottom: 5px;">
<span>{{ achievement.icon }} {{ achievement.title }}</span>
<strong>{{ achievement.count }}/{{ achievement.target }}</strong>
</div>
<div class="progress-bar" style="height: 15px;">
<div class="progress-fill" style="width: {{ (achievement.count / achievement.target * 100)|int }}%;"></div>
</div>
</div>
{% endfor %}
</div>
</div>

<div class="card">
<h2>💡 This Week's Goals</h2>
<ul style="list-style: none; padding: 0;">
{% for suggestion in report.suggestions %}
<li style="padding: 10px; background: #f8f9fa; margin-bottom: 10px; border-radius: 8px; border-left: 4px solid #FF6B00;">{{ suggestion }}</li>
{% endfor %}
</ul>
</div>

<div style="text-align: center; margin: 40px 0;">
{% if not user.profile_completed %}
<a href="/profile-setup" class="btn btn-primary" style="font-size: 1.2rem; padding: 15px 40px;">🤖 Complete Profile for AI Recommendations</a>
{% else %}
<a href="/ai-recommendations" class="btn btn-primary" style="font-size: 1.2rem; padding: 15px 40px;">🤖 View AI Recommendations</a>
{% endif %}
<a href="/recommendations" class="btn btn-outline" style="font-size: 1.2rem; padding: 15px 40px; margin-left: 15px;">🔍 Browse All Jobs</a>
</div>
</div>
"""

PROFILE_SETUP_PAGE = BASE_STYLE + """
<div class="gov-strip">Government of India Initiative | Ministry of Skill Development</div>
<header class="header">
<div class="header-container">
<a href="/" class="logo"><div class="logo-icon">🎓</div><div><h1>Naukri Sathi</h1></div></a>
<nav class="nav-links">
<a href="/dashboard">Dashboard</a>
<a href="/logout">Logout</a>
</nav>
</div>
</header>

<div class="container" style="max-width: 700px; margin-top: 50px;">
<div class="card">
<h2 style="text-align: center; color: #FF6B00;">🤖 Complete Your Profile for AI Recommendations</h2>
<p style="text-align: center; color: #666; margin-bottom: 30px;">Help our AI understand you better to provide personalized job recommendations</p>
{% with messages = get_flashed_messages(with_categories=true) %}
{% if messages %}
{% for category, message in messages %}
<div class="alert alert-{{ category }}">{{ message }}</div>
{% endfor %}
{% endif %}
{% endwith %}
<form method="POST">
<div class="grid-2">
<div class="form-group">
<label>Age</label>
<input type="number" name="age" min="18" max="65" required placeholder="Enter your age" value="{{ user.age or '' }}">
</div>
<div class="form-group">
<label>Gender</label>
<select name="sex" required>
<option value="">Select Gender</option>
<option value="Male" {% if user.sex == 'Male' %}selected{% endif %}>Male</option>
<option value="Female" {% if user.sex == 'Female' %}selected{% endif %}>Female</option>
<option value="Other" {% if user.sex == 'Other' %}selected{% endif %}>Other</option>
</select>
</div>
</div>
<div class="form-group">
<label>Location (City)</label>
<input type="text" name="location" required placeholder="e.g., Mumbai, Delhi, Bangalore" value="{{ user.location or '' }}">
</div>
<div class="form-group">
<label>Current/Expected CTC (₹ per annum)</label>
<input type="number" name="ctc" required placeholder="e.g., 500000" value="{{ user.ctc or '' }}">
</div>
<div class="form-group">
<label>Work Experience</label>
<select name="experience" required>
<option value="">Select Experience</option>
<option value="Fresher" {% if user.experience == 'Fresher' %}selected{% endif %}>Fresher</option>
<option value="0-1 years" {% if user.experience == '0-1 years' %}selected{% endif %}>0-1 years</option>
<option value="1-2 years" {% if user.experience == '1-2 years' %}selected{% endif %}>1-2 years</option>
<option value="2-3 years" {% if user.experience == '2-3 years' %}selected{% endif %}>2-3 years</option>
<option value="3-5 years" {% if user.experience == '3-5 years' %}selected{% endif %}>3-5 years</option>
<option value="5+ years" {% if user.experience == '5+ years' %}selected{% endif %}>5+ years</option>
</select>
</div>
<button type="submit" class="btn btn-primary" style="width: 100%; padding: 15px; font-size: 1.1rem;">✨ Get AI Recommendations</button>
</form>
</div>
</div>
"""

AI_RECOMMENDATIONS_PAGE = BASE_STYLE + """
<style>
.prediction-card { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; border-radius: 15px; padding: 30px; margin-bottom: 20px; }
.prediction-value { font-size: 2.5rem; font-weight: 700; color: #FFD700; }
</style>

<div class="gov-strip">Government of India Initiative | Ministry of Skill Development</div>
<header class="header">
<div class="header-container">
<a href="/" class="logo"><div class="logo-icon">🎓</div><div><h1>Naukri Sathi</h1></div></a>
<nav class="nav-links">
<a href="/dashboard">Dashboard</a>
<a href="/recommendations">Jobs</a>
<a href="/logout">Logout</a>
</nav>
</div>
</header>

<div class="container">
<h1 style="margin: 30px 0; text-align: center;">🤖 AI-Powered Predictions for {{ user.name }}</h1>
<p style="text-align: center; color: #666; font-size: 1.2rem; margin-bottom: 40px;">Based on your profile analysis</p>

<div class="grid-2">
<div class="prediction-card">
<h3 style="color: white;">🎯 Job Match Probability</h3>
<div class="prediction-value">{{ predictions.job_match_probability }}%</div>
<p style="opacity: 0.9; margin-top: 10px;">High chance of getting matched with suitable opportunities</p>
</div>

<div class="prediction-card">
<h3 style="color: white;">💰 Expected Salary Range</h3>
<div class="prediction-value" style="font-size: 1.8rem;">{{ predictions.salary_prediction }}</div>
<p style="opacity: 0.9; margin-top: 10px;">Based on your experience and skills</p>
</div>

<div class="prediction-card">
<h3 style="color: white;">📈 Interview Success Rate</h3>
<div class="prediction-value">{{ predictions.interview_success_rate }}%</div>
<p style="opacity: 0.9; margin-top: 10px;">Your chances of clearing interviews</p>
</div>

<div class="prediction-card">
<h3 style="color: white;">🚀 Career Growth Potential</h3>
<div class="prediction-value" style="font-size: 2rem;">{{ predictions.career_growth }}</div>
<p style="opacity: 0.9; margin-top: 10px;">Your career trajectory looks promising!</p>
</div>
</div>

<div class="card">
<h2>📍 Top Recommended Locations</h2>
<div class="grid-4">
{% for location in predictions.top_locations %}
<div style="text-align: center; padding: 20px; background: #f8f9fa; border-radius: 10px;">
<div style="font-size: 2rem;">📍</div>
<strong>{{ location }}</strong>
</div>
{% endfor %}
</div>
</div>

<div class="card">
<h2>💡 Skills to Learn Next</h2>
<div style="display: flex; flex-wrap: wrap; gap: 10px;">
{% for skill in predictions.skill_recommendations %}
<span class="badge" style="background: linear-gradient(45deg, #FF6B00, #FFD700); color: white; padding: 10px 20px; font-size: 1rem;">{{ skill }}</span>
{% endfor %}
</div>
</div>

<div style="text-align: center; margin: 40px 0;">
<a href="/recommendations" class="btn btn-primary" style="font-size: 1.2rem; padding: 15px 40px;">🔍 Browse Recommended Jobs</a>
<a href="/dashboard" class="btn btn-outline" style="font-size: 1.2rem; padding: 15px 40px; margin-left: 15px;">← Back to Dashboard</a>
</div>
</div>
"""

INTERNSHIP_BROWSER_PAGE = BASE_STYLE + """
<style>
.filter-section { background: white; padding: 20px; border-radius: 10px; margin-bottom: 30px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
.internship-card { background: white; padding: 20px; border-radius: 12px; border: 2px solid #e0e0e0; margin-bottom: 15px; transition: all 0.3s; }
.internship-card:hover { border-color: #FF6B00; transform: translateY(-3px); box-shadow: 0 5px 20px rgba(255, 107, 0, 0.2); }
</style>

<div class="gov-strip">Government of India Initiative | Ministry of Skill Development</div>
<header class="header">
<div class="header-container">
<a href="/" class="logo"><div class="logo-icon">🎓</div><div><h1>Naukri Sathi</h1></div></a>
<nav class="nav-links">
<a href="/">Home</a>
<a href="/login">Login</a>
<a href="/register" class="btn btn-primary">Get Started</a>
</nav>
</div>
</header>

<div class="container">
<h1 style="margin: 30px 0; text-align: center;">🔍 Browse Latest Internships</h1>
<p style="text-align: center; color: #666; font-size: 1.2rem; margin-bottom: 30px;">No resume required - Start exploring opportunities!</p>

<div class="filter-section">
<div class="grid-4">
<div class="form-group" style="margin: 0;">
<label>Location</label>
<select style="padding: 10px;">
<option>All Locations</option>
<option>Bangalore</option>
<option>Delhi</option>
<option>Mumbai</option>
<option>Hyderabad</option>
<option>Pune</option>
</select>
</div>
<div class="form-group" style="margin: 0;">
<label>Category</label>
<select style="padding: 10px;">
<option>All Categories</option>
<option>Technology</option>
<option>Marketing</option>
<option>Design</option>
<option>Sales</option>
<option>HR</option>
</select>
</div>
<div class="form-group" style="margin: 0;">
<label>Duration</label>
<select style="padding: 10px;">
<option>All Durations</option>
<option>3 months</option>
<option>6 months</option>
<option>1 year</option>
</select>
</div>
<div class="form-group" style="margin: 0;">
<label>Stipend</label>
<select style="padding: 10px;">
<option>All Ranges</option>
<option>₹5,000 - ₹10,000</option>
<option>₹10,000 - ₹15,000</option>
<option>₹15,000+</option>
</select>
</div>
</div>
</div>

<div style="margin-bottom: 20px;">
<strong>{{ internships|length }} internships found</strong>
</div>

{% for internship in internships %}
<div class="internship-card">
<div style="display: flex; justify-content: space-between; align-items: start;">
<div style="flex: 1;">
<h3 style="color: #2c3e50; font-size: 1.4rem; margin-bottom: 8px;">{{ internship.icon }} {{ internship.title }}</h3>
<p style="font-size: 1.1rem; color: #666; margin-bottom: 10px;"><strong>{{ internship.company }}</strong></p>
<div style="display: flex; gap: 20px; flex-wrap: wrap; margin: 10px 0;">
<span style="color: #666;">📍 {{ internship.location }}</span>
<span style="color: #FF6B00; font-weight: 600;">💰 {{ internship.stipend }}</span>
<span style="color: #666;">⏱️ {{ internship.duration }}</span>
</div>
{% if internship.easy_apply %}
<span class="badge badge-success">✨ Easy Apply - No Resume Needed!</span>
{% endif %}
</div>
<div style="text-align: right;">
<a href="/register" class="btn btn-primary">Apply Now</a>
<p style="margin-top: 10px; color: #888; font-size: 0.9rem;">Quick 2-min process</p>
</div>
</div>
</div>
{% endfor %}

<div style="text-align: center; margin: 40px 0;">
<p style="font-size: 1.2rem; color: #666; margin-bottom: 20px;">Want personalized recommendations?</p>
<a href="/register" class="btn btn-primary" style="font-size: 1.2rem; padding: 15px 40px;">Create Free Account</a>
</div>
</div>
"""

RECOMMENDATIONS_PAGE = BASE_STYLE + """
<style>
.job-card { background: white; padding: 25px; border-radius: 12px; border-left: 5px solid #FF6B00; transition: all 0.3s; }
.job-card:hover { transform: translateX(5px); box-shadow: 0 5px 20px rgba(0,0,0,0.15); }
.match-score { background: linear-gradient(45deg, #28a745, #20c997); color: white; padding: 8px 15px; border-radius: 20px; font-weight: 600; display: inline-block; }
.filter-tabs { display: flex; gap: 10px; margin-bottom: 30px; flex-wrap: wrap; }
.filter-tab { padding: 10px 20px; border: 2px solid #ddd; border-radius: 25px; background: white; cursor: pointer; transition: all 0.3s; text-decoration: none; color: #333; font-weight: 600; }
.filter-tab:hover, .filter-tab.active { background: #FF6B00; color: white; border-color: #FF6B00; }
</style>

<div class="gov-strip">Government of India Initiative | Ministry of Skill Development</div>
<header class="header">
<div class="header-container">
<a href="/" class="logo"><div class="logo-icon">🎓</div><div><h1>Naukri Sathi</h1></div></a>
<nav class="nav-links">
<a href="/dashboard">Dashboard</a>
<a href="/recommendations">Jobs</a>
<a href="/profile">Profile</a>
<a href="/logout">Logout</a>
</nav>
</div>
</header>

<div class="container">
{% with messages = get_flashed_messages(with_categories=true) %}
{% if messages %}
{% for category, message in messages %}
<div class="alert alert-{{ category }} animate">{{ message }}</div>
{% endfor %}
{% endif %}
{% endwith %}

<h1 style="margin: 30px 0;">🎯 Recommended Opportunities for You</h1>

<div class="filter-tabs">
<a href="/recommendations?category=all" class="filter-tab {% if category == 'all' %}active{% endif %}">All</a>
<a href="/recommendations?category=private" class="filter-tab {% if category == 'private' %}active{% endif %}">Private Jobs</a>
<a href="/recommendations?category=government" class="filter-tab {% if category == 'government' %}active{% endif %}">🏛️ Government</a>
<a href="/recommendations?category=international" class="filter-tab {% if category == 'international' %}active{% endif %}">🌐 International</a>
</div>

{% for job in jobs %}
<div class="job-card animate">
<div style="display: flex; justify-content: space-between; align-items: start;">
<div style="flex: 1;">
<div style="display: flex; align-items: center; gap: 15px; margin-bottom: 10px;">
<div style="font-size: 3rem;">{{ job.logo }}</div>
<div>
<h3 style="color: #2c3e50; font-size: 1.5rem; margin-bottom: 5px;">{{ job.title }}</h3>
<p style="font-size: 1.1rem; color: #666;"><strong>{{ job.company }}</strong></p>
</div>
</div>
<div style="display: flex; gap: 20px; flex-wrap: wrap; margin: 15px 0;">
<span style="color: #666;">📍 {{ job.location }}</span>
<span style="color: #666;">💼 {{ job.mode }}</span>
<span style="color: #FF6B00; font-weight: 600;">💰 {{ job.stipend }}</span>
<span style="color: #666;">⏱️ {{ job.duration }}</span>
<span style="color: #666;">👥 {{ job.applicants }} applicants</span>
<span style="color: #FFD700;">⭐ {{ job.rating }}</span>
</div>
<div style="margin: 15px 0;">
<strong>Required Skills:</strong>
<div style="margin-top: 8px;">
{% for skill in job.skills %}
<span class="badge" style="background: #e3f2fd; color: #1976d2;">{{ skill }}</span>
{% endfor %}
</div>
</div>
</div>
<div style="text-align: right;">
<div class="match-score">{{ job.match_score }}% Match</div>
<div style="margin-top: 20px;">
<a href="/job/{{ job.id }}" class="btn btn-outline" style="display: block; margin-bottom: 10px;">View Details</a>
<a href="/apply/{{ job.id }}" class="btn btn-primary" style="display: block;">Apply Now</a>
</div>
</div>
</div>
</div>
{% endfor %}

<div style="text-align: center; margin: 40px 0;">
<a href="/ats-score" class="btn btn-outline" style="margin: 0 10px;">📄 Check ATS Score</a>
<a href="/skill-gap" class="btn btn-outline" style="margin: 0 10px;">📊 Skill Gap Analysis</a>
<a href="/interview-prep" class="btn btn-outline" style="margin: 0 10px;">🎯 Interview Prep</a>
</div>
</div>
"""

JOB_DETAILS_PAGE = BASE_STYLE + """
<div class="gov-strip">Government of India Initiative | Ministry of Skill Development</div>
<header class="header">
<div class="header-container">
<a href="/" class="logo"><div class="logo-icon">🎓</div><div><h1>Naukri Sathi</h1></div></a>
<nav class="nav-links">
<a href="/dashboard">Dashboard</a>
<a href="/recommendations">Jobs</a>
<a href="/logout">Logout</a>
</nav>
</div>
</header>

<div class="container">
{% if job %}
<div style="margin: 30px 0;">
<a href="/recommendations" style="color: #FF6B00; text-decoration: none; font-weight: 600;">← Back to Jobs</a>
</div>

<div class="card">
<div style="display: flex; align-items: center; gap: 20px; margin-bottom: 30px;">
<div style="font-size: 4rem;">{{ job.logo }}</div>
<div>
<h1 style="color: #2c3e50; margin-bottom: 10px;">{{ job.title }}</h1>
<h2 style="color: #666; font-size: 1.5rem; font-weight: 500;">{{ job.company }}</h2>
</div>
</div>

<div class="grid-4" style="margin: 30px 0;">
<div style="text-align: center; padding: 20px; background: #f8f9fa; border-radius: 10px;">
<div style="font-size: 2rem; margin-bottom: 10px;">📍</div>
<strong>{{ job.location }}</strong>
<p style="color: #666; margin: 0;">{{ job.mode }}</p>
</div>
<div style="text-align: center; padding: 20px; background: #f8f9fa; border-radius: 10px;">
<div style="font-size: 2rem; margin-bottom: 10px;">💰</div>
<strong>{{ job.stipend }}</strong>
<p style="color: #666; margin: 0;">Salary/Stipend</p>
</div>
<div style="text-align: center; padding: 20px; background: #f8f9fa; border-radius: 10px;">
<div style="font-size: 2rem; margin-bottom: 10px;">⏱️</div>
<strong>{{ job.duration }}</strong>
<p style="color: #666; margin: 0;">Duration</p>
</div>
<div style="text-align: center; padding: 20px; background: #f8f9fa; border-radius: 10px;">
<div style="font-size: 2rem; margin-bottom: 10px;">👥</div>
<strong>{{ job.applicants }}</strong>
<p style="color: #666; margin: 0;">Applicants</p>
</div>
</div>

<div style="margin: 30px 0;">
<h3 style="color: #FF6B00; margin-bottom: 15px;">Required Skills</h3>
<div style="display: flex; flex-wrap: wrap; gap: 10px;">
{% for skill in job.skills %}
<span class="badge" style="background: linear-gradient(45deg, #667eea, #764ba2); color: white; padding: 10px 20px; font-size: 1rem;">{{ skill }}</span>
{% endfor %}
</div>
</div>

<div style="text-align: center; margin: 40px 0;">
<a href="/apply/{{ job.id }}" class="btn btn-primary" style="font-size: 1.3rem; padding: 18px 50px;">Apply for this Position</a>
</div>
</div>

{% if company %}
<div class="card">
<h2>🎯 Interview Preparation for {{ job.company }}</h2>
<div class="grid-3" style="margin: 20px 0;">
<div style="text-align: center; padding: 20px; background: #f8f9fa; border-radius: 10px;">
<strong>Difficulty:</strong>
<p style="color: #FF6B00; font-size: 1.3rem; margin: 5px 0;">{{ company.difficulty }}</p>
</div>
<div style="text-align: center; padding: 20px; background: #f8f9fa; border-radius: 10px;">
<strong>Interview Rounds:</strong>
<p style="color: #FF6B00; font-size: 1.3rem; margin: 5px 0;">{{ company.rounds }}</p>
</div>
<div style="text-align: center; padding: 20px; background: #f8f9fa; border-radius: 10px;">
<strong>Company Rating:</strong>
<p style="color: #FFD700; font-size: 1.3rem; margin: 5px 0;">⭐ {{ company.rating }}</p>
</div>
</div>

<div class="grid-2">
<div>
<h3 style="color: #2c3e50; margin: 20px 0;">Interview Process</h3>
<ol style="padding-left: 20px;">
{% for round in company.process %}
<li style="margin: 10px 0; font-size: 1.1rem;">{{ round }}</li>
{% endfor %}
</ol>
</div>
<div>
<h3 style="color: #2c3e50; margin: 20px 0;">Technical Questions</h3>
<ul style="padding-left: 20px;">
{% for question in company.tech_questions %}
<li style="margin: 10px 0; color: #666;">{{ question }}</li>
{% endfor %}
</ul>
</div>
</div>

<div style="margin: 30px 0;">
<h3 style="color: #2c3e50; margin-bottom: 15px;">HR Questions to Prepare</h3>
<div style="display: flex; flex-wrap: wrap; gap: 10px;">
{% for question in company.hr_questions %}
<span class="badge" style="background: #e3f2fd; color: #1976d2; padding: 10px 15px;">{{ question }}</span>
{% endfor %}
</div>
</div>

<div style="background: #fff3cd; padding: 20px; border-radius: 10px; border-left: 4px solid #ffc107;">
<h3 style="color: #856404; margin-bottom: 15px;">💡 Pro Tips</h3>
<ul style="padding-left: 20px;">
{% for tip in company.tips %}
<li style="margin: 10px 0; color: #856404;">{{ tip }}</li>
{% endfor %}
</ul>
</div>
</div>
{% endif %}

{% else %}
<div class="alert alert-danger">Job not found</div>
{% endif %}
</div>
"""

ATS_SCORE_PAGE = BASE_STYLE + """
<style>
.score-circle { width: 200px; height: 200px; border-radius: 50%; background: conic-gradient(#28a745 0% 78%, #e0e0e0 78% 100%); display: flex; align-items: center; justify-content: center; margin: 0 auto; position: relative; }
.score-inner { width: 160px; height: 160px; border-radius: 50%; background: white; display: flex; align-items: center; justify-content: center; flex-direction: column; }
.score-number { font-size: 3rem; font-weight: 700; color: #28a745; }
</style>

<div class="gov-strip">Government of India Initiative | Ministry of Skill Development</div>
<header class="header">
<div class="header-container">
<a href="/" class="logo"><div class="logo-icon">🎓</div><div><h1>Naukri Sathi</h1></div></a>
<nav class="nav-links">
<a href="/dashboard">Dashboard</a>
<a href="/recommendations">Jobs</a>
<a href="/logout">Logout</a>
</nav>
</div>
</header>

<div class="container">
<h1 style="margin: 30px 0; text-align: center;">📄 Your ATS Score</h1>

<div class="card" style="text-align: center;">
<div class="score-circle">
<div class="score-inner">
<div class="score-number">{{ user.ats_score }}</div>
<div style="color: #666;">/ 100</div>
</div>
</div>
<h2 style="margin: 30px 0; color: #28a745;">Good Score!</h2>
<p style="color: #666; font-size: 1.1rem;">Your resume is well-optimized for Applicant Tracking Systems</p>
</div>

<div class="card">
<h2>📊 Score Breakdown</h2>
<div class="grid-2">
<div>
<div style="display: flex; justify-content: space-between; margin-bottom: 10px;">
<span>Keywords Match</span>
<strong>85%</strong>
</div>
<div class="progress-bar">
<div class="progress-fill" style="width: 85%;"></div>
</div>
</div>
<div>
<div style="display: flex; justify-content: space-between; margin-bottom: 10px;">
<span>Format Quality</span>
<strong>90%</strong>
</div>
<div class="progress-bar">
<div class="progress-fill" style="width: 90%;"></div>
</div>
</div>
<div>
<div style="display: flex; justify-content: space-between; margin-bottom: 10px;">
<span>Content Relevance</span>
<strong>75%</strong>
</div>
<div class="progress-bar">
<div class="progress-fill" style="width: 75%;"></div>
</div>
</div>
<div>
<div style="display: flex; justify-content: space-between; margin-bottom: 10px;">
<span>Skills Alignment</span>
<strong>80%</strong>
</div>
<div class="progress-bar">
<div class="progress-fill" style="width: 80%;"></div>
</div>
</div>
</div>
</div>

<div class="card">
<h2>💡 Recommendations to Improve</h2>
<ul style="padding-left: 20px;">
<li style="margin: 15px 0; font-size: 1.1rem;">Add more industry-specific keywords related to your target roles</li>
<li style="margin: 15px 0; font-size: 1.1rem;">Include quantifiable achievements with numbers and metrics</li>
<li style="margin: 15px 0; font-size: 1.1rem;">Update your skills section with trending technologies</li>
<li style="margin: 15px 0; font-size: 1.1rem;">Ensure consistent formatting throughout the document</li>
</ul>
</div>

<div style="text-align: center; margin: 40px 0;">
<a href="/skill-gap" class="btn btn-primary" style="margin: 0 10px;">View Skill Gap Analysis</a>
<a href="/recommendations" class="btn btn-outline" style="margin: 0 10px;">Browse Jobs</a>
</div>
</div>
"""

SKILL_GAP_PAGE = BASE_STYLE + """
<div class="gov-strip">Government of India Initiative | Ministry of Skill Development</div>
<header class="header">
<div class="header-container">
<a href="/" class="logo"><div class="logo-icon">🎓</div><div><h1>Naukri Sathi</h1></div></a>
<nav class="nav-links">
<a href="/dashboard">Dashboard</a>
<a href="/recommendations">Jobs</a>
<a href="/logout">Logout</a>
</nav>
</div>
</header>

<div class="container">
<h1 style="margin: 30px 0;">📊 Skill Gap Analysis</h1>

<div class="card">
<h2>🎯 Skills You Need to Develop</h2>
{% for gap in gaps %}
<div style="margin: 30px 0; padding: 20px; background: #f8f9fa; border-radius: 10px;">
<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px;">
<div>
<h3 style="color: #2c3e50; margin-bottom: 5px;">{{ gap.skill }}</h3>
<span class="badge badge-{% if gap.importance == 'High' %}warning{% else %}success{% endif %}">{{ gap.importance }} Priority</span>
</div>
<div style="text-align: right;">
<div style="font-size: 0.9rem; color: #666;">Current: {{ gap.current }}%</div>
<div style="font-size: 0.9rem; color: #666;">Required: {{ gap.required }}%</div>
</div>
</div>
<div style="margin-bottom: 10px;">
<div class="progress-bar">
<div class="progress-fill" style="width: {{ gap.current }}%; background: #6c757d;">Current</div>
</div>
</div>
<div>
<div class="progress-bar">
<div class="progress-fill" style="width: {{ gap.required }}%;">Target</div>
</div>
</div>
</div>
{% endfor %}
</div>

<div class="card">
<h2>📚 Recommended Courses</h2>
<div class="grid-3">
{% for course in courses %}
<div style="background: #f8f9fa; padding: 20px; border-radius: 10px; text-align: center;">
<div style="font-size: 3rem; margin-bottom: 10px;">{{ course.icon }}</div>
<h3 style="color: #2c3e50; font-size: 1.1rem; margin-bottom: 10px;">{{ course.title }}</h3>
<p style="color: #666; margin-bottom: 10px;">{{ course.platform }}</p>
<div style="display: flex; justify-content: space-between; margin-bottom: 15px;">
<span style="color: #666;">⏱️ {{ course.duration }}</span>
<span style="color: #FFD700;">⭐ {{ course.rating }}</span>
</div>
<div style="margin-bottom: 15px;">
{% for skill in course.skills %}
<span class="badge" style="background: #e3f2fd; color: #1976d2; font-size: 0.85rem;">{{ skill }}</span>
{% endfor %}
</div>
<strong style="color: #28a745; font-size: 1.2rem;">{{ course.price }}</strong>
<br>
<a href="#" class="btn btn-primary" style="margin-top: 15px; width: 100%;">Enroll Now</a>
</div>
{% endfor %}
</div>
</div>

<div style="text-align: center; margin: 40px 0;">
<a href="/recommendations" class="btn btn-outline">Back to Jobs</a>
</div>
</div>
"""

INTERVIEW_PREP_PAGE = BASE_STYLE + """
<div class="gov-strip">Government of India Initiative | Ministry of Skill Development</div>
<header class="header">
<div class="header-container">
<a href="/" class="logo"><div class="logo-icon">🎓</div><div><h1>Naukri Sathi</h1></div></a>
<nav class="nav-links">
<a href="/dashboard">Dashboard</a>
<a href="/recommendations">Jobs</a>
<a href="/logout">Logout</a>
</nav>
</div>
</header>

<div class="container">
<h1 style="margin: 30px 0;">🎯 Interview Preparation</h1>

{% for company_name, info in companies.items() %}
<div class="card">
<h2>{{ company_name }}</h2>
<div class="grid-3" style="margin: 20px 0;">
<div style="text-align: center; padding: 20px; background: #f8f9fa; border-radius: 10px;">
<strong>Difficulty:</strong>
<p style="color: #FF6B00; font-size: 1.3rem; margin: 5px 0;">{{ info.difficulty }}</p>
</div>
<div style="text-align: center; padding: 20px; background: #f8f9fa; border-radius: 10px;">
<strong>Rounds:</strong>
<p style="color: #FF6B00; font-size: 1.3rem; margin: 5px 0;">{{ info.rounds }}</p>
</div>
<div style="text-align: center; padding: 20px; background: #f8f9fa; border-radius: 10px;">
<strong>Rating:</strong>
<p style="color: #FFD700; font-size: 1.3rem; margin: 5px 0;">⭐ {{ info.rating }}</p>
</div>
</div>

<div class="grid-2">
<div>
<h3 style="color: #2c3e50;">Interview Process</h3>
<ol style="padding-left: 20px;">
{% for round in info.process %}
<li style="margin: 10px 0;">{{ round }}</li>
{% endfor %}
</ol>
</div>
<div>
<h3 style="color: #2c3e50;">Common Technical Questions</h3>
<ul style="padding-left: 20px;">
{% for question in info.tech_questions %}
<li style="margin: 10px 0; color: #666;">{{ question }}</li>
{% endfor %}
</ul>
</div>
</div>

<div style="margin: 20px 0;">
<h3 style="color: #2c3e50;">HR Questions</h3>
<div style="display: flex; flex-wrap: wrap; gap: 10px;">
{% for question in info.hr_questions %}
<span class="badge" style="background: #e3f2fd; color: #1976d2; padding: 10px 15px;">{{ question }}</span>
{% endfor %}
</div>
</div>

<div style="background: #d4edda; padding: 20px; border-radius: 10px; border-left: 4px solid #28a745;">
<h3 style="color: #155724; margin-bottom: 15px;">💡 Preparation Tips</h3>
<ul style="padding-left: 20px;">
{% for tip in info.tips %}
<li style="margin: 10px 0; color: #155724;">{{ tip }}</li>
{% endfor %}
</ul>
</div>
</div>
{% endfor %}
</div>
"""

GOVT_SCHEMES_PAGE = BASE_STYLE + """
<div class="gov-strip">Government of India Initiative | Ministry of Skill Development</div>
<header class="header">
<div class="header-container">
<a href="/" class="logo"><div class="logo-icon">🎓</div><div><h1>Naukri Sathi</h1></div></a>
<nav class="nav-links">
<a href="/dashboard">Dashboard</a>
<a href="/recommendations">Jobs</a>
<a href="/logout">Logout</a>
</nav>
</div>
</header>

<div class="container">
<h1 style="margin: 30px 0;">🏛️ Government Schemes & Initiatives</h1>

<div class="grid">
{% for scheme in schemes %}
<div class="card">
<div style="font-size: 3rem; text-align: center; margin-bottom: 15px;">{{ scheme.icon }}</div>
<h3 style="color: #FF6B00; text-align: center; margin-bottom: 10px;">{{ scheme.name }}</h3>
<p style="text-align: center; color: #666; margin-bottom: 15px;"><strong>{{ scheme.ministry }}</strong></p>
<p style="margin-bottom: 20px;">{{ scheme.description }}</p>
<div style="background: #f8f9fa; padding: 15px; border-radius: 8px; margin-bottom: 15px;">
<strong>Benefits:</strong>
<p style="margin: 5px 0; color: #666;">{{ scheme.benefits }}</p>
</div>
<div style="display: flex; justify-content: space-between; align-items: center;">
<span style="color: #666;">📅 {{ scheme.deadline }}</span>
<span class="badge badge-success">{{ scheme.status }}</span>
</div>
<a href="#" class="btn btn-primary" style="width: 100%; margin-top: 15px;">Apply Now</a>
</div>
{% endfor %}
</div>
</div>
"""

SUCCESS_STORIES_PAGE = BASE_STYLE + """
<style>
.story-card { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; border-radius: 15px; }
</style>

<div class="gov-strip">Government of India Initiative | Ministry of Skill Development</div>
<header class="header">
<div class="header-container">
<a href="/" class="logo"><div class="logo-icon">🎓</div><div><h1>Naukri Sathi</h1></div></a>
<nav class="nav-links">
<a href="/dashboard">Dashboard</a>
<a href="/recommendations">Jobs</a>
<a href="/logout">Logout</a>
</nav>
</div>
</header>

<div class="container">
<h1 style="margin: 30px 0; text-align: center;">🌟 Success Stories</h1>
<p style="text-align: center; color: #666; font-size: 1.2rem; margin-bottom: 40px;">Real stories from students who found their dream jobs</p>

<div class="grid-2">
{% for story in stories %}
<div class="story-card">
<div style="font-size: 4rem; text-align: center; margin-bottom: 20px;">{{ story.icon }}</div>
<h2 style="color: white; text-align: center; margin-bottom: 10px;">{{ story.name }}</h2>
<p style="text-align: center; opacity: 0.9; margin-bottom: 20px;">{{ story.from }} → {{ story.company }}</p>
<div style="background: rgba(255,255,255,0.1); padding: 20px; border-radius: 10px; margin-bottom: 20px;">
<div style="display: flex; justify-content: space-around; text-align: center;">
<div>
<div style="font-size: 1.5rem; font-weight: 700; color: #FFD700;">{{ story.position }}</div>
<div style="opacity: 0.9;">Position</div>
</div>
<div>
<div style="font-size: 1.5rem; font-weight: 700; color: #FFD700;">{{ story.salary }}</div>
<div style="opacity: 0.9;">Package</div>
</div>
</div>
</div>
<p style="text-align: center; font-size: 1.1rem; line-height: 1.8;">{{ story.story }}</p>
</div>
{% endfor %}
</div>

<div class="card" style="margin-top: 40px; text-align: center;">
<h2>Ready to Write Your Success Story?</h2>
<p style="color: #666; font-size: 1.1rem; margin: 20px 0;">Join thousands of students who found their dream careers with Naukri Sathi</p>
<a href="/recommendations" class="btn btn-primary" style="font-size: 1.2rem; padding: 15px 40px;">Start Your Journey</a>
</div>
</div>
"""

PROFILE_PAGE = BASE_STYLE + """
<div class="gov-strip">Government of India Initiative | Ministry of Skill Development</div>
<header class="header">
<div class="header-container">
<a href="/" class="logo"><div class="logo-icon">🎓</div><div><h1>Naukri Sathi</h1></div></a>
<nav class="nav-links">
<a href="/dashboard">Dashboard</a>
<a href="/recommendations">Jobs</a>
<a href="/profile">Profile</a>
<a href="/logout">Logout</a>
</nav>
</div>
</header>

<div class="container">
<h1 style="margin: 30px 0;">👤 My Profile</h1>

<div class="grid-2">
<div class="card">
<h2>Personal Information</h2>
<div style="margin: 20px 0;">
<div style="margin-bottom: 15px;">
<strong>Name:</strong> {{ user.name }}
</div>
<div style="margin-bottom: 15px;">
<strong>Email:</strong> {{ user.email }}
</div>
{% if user.age %}
<div style="margin-bottom: 15px;">
<strong>Age:</strong> {{ user.age }} years
</div>
{% endif %}
{% if user.sex %}
<div style="margin-bottom: 15px;">
<strong>Gender:</strong> {{ user.sex }}
</div>
{% endif %}
{% if user.location %}
<div style="margin-bottom: 15px;">
<strong>Location:</strong> {{ user.location }}
</div>
{% endif %}
{% if user.education %}
<div style="margin-bottom: 15px;">
<strong>Education:</strong> {{ user.education }}
</div>
{% endif %}
{% if user.college %}
<div style="margin-bottom: 15px;">
<strong>College:</strong> {{ user.college }}
</div>
{% endif %}
<div style="margin-bottom: 15px;">
<strong>Experience:</strong> {{ user.experience }}
</div>
{% if user.ctc %}
<div style="margin-bottom: 15px;">
<strong>CTC:</strong> ₹{{ user.ctc|int }}
</div>
{% endif %}
</div>
{% if not user.profile_completed %}
<a href="/profile-setup" class="btn btn-primary" style="width: 100%;">Complete Profile</a>
{% endif %}
</div>

<div class="card">
<h2>Skills</h2>
<div style="display: flex; flex-wrap: wrap; gap: 10px; margin: 20px 0;">
{% for skill in user.skills %}
<span class="badge" style="background: linear-gradient(45deg, #667eea, #764ba2); color: white; padding: 10px 20px; font-size: 1rem;">{{ skill }}</span>
{% endfor %}
</div>
</div>
</div>

<div class="grid-3">
<div class="card" style="text-align: center;">
<h3>Applications</h3>
<div style="font-size: 3rem; color: #FF6B00; font-weight: 700; margin: 20px 0;">{{ user.applications }}</div>
<p style="color: #666;">Total Sent</p>
</div>
<div class="card" style="text-align: center;">
<h3>Interviews</h3>
<div style="font-size: 3rem; color: #FF6B00; font-weight: 700; margin: 20px 0;">{{ user.interviews }}</div>
<p style="color: #666;">Scheduled</p>
</div>
<div class="card" style="text-align: center;">
<h3>ATS Score</h3>
<div style="font-size: 3rem; color: #28a745; font-weight: 700; margin: 20px 0;">{{ user.ats_score }}</div>
<p style="color: #666;">Out of 100</p>
</div>
</div>
</div>
"""

ADMIN_PAGE = BASE_STYLE + """
<div class="gov-strip">Government of India - Admin Panel</div>
<header class="header">
<div class="header-container">
<a href="/" class="logo"><div class="logo-icon">🎓</div><div><h1>Naukri Sathi Admin</h1></div></a>
<nav class="nav-links">
<a href="/admin">Admin Panel</a>
<a href="/logout">Logout</a>
</nav>
</div>
</header>

<div class="container">
<h1 style="margin: 30px 0;">⚙️ Admin Dashboard</h1>

<div class="grid-4">
<div class="card" style="text-align: center; background: linear-gradient(135deg, #667eea, #764ba2); color: white;">
<div style="font-size: 3rem; font-weight: 700; margin-bottom: 10px;">{{ stats.total_users }}</div>
<div style="font-size: 1.2rem;">Total Users</div>
</div>
<div class="card" style="text-align: center; background: linear-gradient(135deg, #FF6B00, #FF8533); color: white;">
<div style="font-size: 3rem; font-weight: 700; margin-bottom: 10px;">{{ stats.total_jobs }}</div>
<div style="font-size: 1.2rem;">Total Jobs</div>
</div>
<div class="card" style="text-align: center; background: linear-gradient(135deg, #28a745, #20c997); color: white;">
<div style="font-size: 3rem; font-weight: 700; margin-bottom: 10px;">{{ stats.total_applications }}</div>
<div style="font-size: 1.2rem;">Applications</div>
</div>
<div class="card" style="text-align: center; background: linear-gradient(135deg, #FFD700, #FFA500); color: white;">
<div style="font-size: 3rem; font-weight: 700; margin-bottom: 10px;">{{ stats.active_schemes }}</div>
<div style="font-size: 1.2rem;">Active Schemes</div>
</div>
</div>

<div class="card">
<h2>👥 Registered Users</h2>
<div style="overflow-x: auto;">
<table style="width: 100%; border-collapse: collapse;">
<thead>
<tr style="background: #f8f9fa; text-align: left;">
<th style="padding: 12px; border-bottom: 2px solid #ddd;">ID</th>
<th style="padding: 12px; border-bottom: 2px solid #ddd;">Name</th>
<th style="padding: 12px; border-bottom: 2px solid #ddd;">Email</th>
<th style="padding: 12px; border-bottom: 2px solid #ddd;">Role</th>
<th style="padding: 12px; border-bottom: 2px solid #ddd;">Applications</th>
<th style="padding: 12px; border-bottom: 2px solid #ddd;">Profile Status</th>
</tr>
</thead>
<tbody>
{% for email, user in users.items() %}
<tr style="border-bottom: 1px solid #e0e0e0;">
<td style="padding: 12px;">{{ user.id }}</td>
<td style="padding: 12px;">{{ user.name }}</td>
<td style="padding: 12px;">{{ user.email }}</td>
<td style="padding: 12px;">
<span class="badge {% if user.role == 'admin' %}badge-warning{% else %}badge-success{% endif %}">{{ user.role }}</span>
</td>
<td style="padding: 12px;">{{ user.get('applications', 0) }}</td>
<td style="padding: 12px;">
{% if user.get('profile_completed') %}
<span style="color: #28a745;">✓ Complete</span>
{% else %}
<span style="color: #ffc107;">○ Incomplete</span>
{% endif %}
</td>
</tr>
{% endfor %}
</tbody>
</table>
</div>
</div>

<div class="card">
<h2>💼 Job Listings</h2>
<div style="overflow-x: auto;">
<table style="width: 100%; border-collapse: collapse;">
<thead>
<tr style="background: #f8f9fa; text-align: left;">
<th style="padding: 12px; border-bottom: 2px solid #ddd;">ID</th>
<th style="padding: 12px; border-bottom: 2px solid #ddd;">Title</th>
<th style="padding: 12px; border-bottom: 2px solid #ddd;">Company</th>
<th style="padding: 12px; border-bottom: 2px solid #ddd;">Category</th>
<th style="padding: 12px; border-bottom: 2px solid #ddd;">Location</th>
<th style="padding: 12px; border-bottom: 2px solid #ddd;">Applicants</th>
<th style="padding: 12px; border-bottom: 2px solid #ddd;">Rating</th>
</tr>
</thead>
<tbody>
{% for job in jobs %}
<tr style="border-bottom: 1px solid #e0e0e0;">
<td style="padding: 12px;">{{ job.id }}</td>
<td style="padding: 12px;"><strong>{{ job.title }}</strong></td>
<td style="padding: 12px;">{{ job.company }}</td>
<td style="padding: 12px;">
<span class="badge {% if job.category == 'Government' %}badge-warning{% else %}badge-success{% endif %}">{{ job.category }}</span>
</td>
<td style="padding: 12px;">{{ job.location }}</td>
<td style="padding: 12px;"><strong>{{ job.applicants }}</strong></td>
<td style="padding: 12px;">⭐ {{ job.rating }}</td>
</tr>
{% endfor %}
</tbody>
</table>
</div>
</div>

<div class="card">
<h2>📊 Platform Analytics</h2>
<div class="grid-2">
<div style="background: #f8f9fa; padding: 20px; border-radius: 10px;">
<h3 style="color: #2c3e50; margin-bottom: 15px;">User Engagement</h3>
<div class="progress-bar" style="margin-bottom: 10px;">
<div class="progress-fill" style="width: 75%;">75% Active Users</div>
</div>
<p style="color: #666; margin: 0;">Users active in last 7 days</p>
</div>
<div style="background: #f8f9fa; padding: 20px; border-radius: 10px;">
<h3 style="color: #2c3e50; margin-bottom: 15px;">Application Success Rate</h3>
<div class="progress-bar" style="margin-bottom: 10px;">
<div class="progress-fill" style="width: 68%;">68% Success</div>
</div>
<p style="color: #666; margin: 0;">Applications converted to interviews</p>
</div>
<div style="background: #f8f9fa; padding: 20px; border-radius: 10px;">
<h3 style="color: #2c3e50; margin-bottom: 15px;">Platform Growth</h3>
<div class="progress-bar" style="margin-bottom: 10px;">
<div class="progress-fill" style="width: 85%; background: linear-gradient(45deg, #28a745, #20c997);">+85%</div>
</div>
<p style="color: #666; margin: 0;">User growth this month</p>
</div>
<div style="background: #f8f9fa; padding: 20px; border-radius: 10px;">
<h3 style="color: #2c3e50; margin-bottom: 15px;">Job Fulfillment</h3>
<div class="progress-bar" style="margin-bottom: 10px;">
<div class="progress-fill" style="width: 92%; background: linear-gradient(45deg, #667eea, #764ba2);">92%</div>
</div>
<p style="color: #666; margin: 0;">Positions successfully filled</p>
</div>
</div>
</div>
</div>
"""

# Run the application
if __name__ == '__main__':
    print("=" * 60)
    print("🎓 Naukri Sathi - Career Recommendation Platform")
    print("=" * 60)
    print("\n✅ Server starting on http://localhost:5000")
    print("\n📧 Login Credentials:")
    print("   Student: rahul@example.com / password123")
    print("   Admin: admin@gov.in / admin123")
    print("\n🌟 Features:")
    print("   • Multilingual Support (6+ Indian languages)")
    print("   • AI-Based Job Recommendations")
    print("   • Profile Setup for Personalized Predictions")
    print("   • Interactive India Map")
    print("   • Internship Browser (No Resume Required)")
    print("   • Gamification System")
    print("   • ATS Score Checker")
    print("   • Skill Gap Analysis")
    print("   • Government Schemes")
    print("   • Interview Preparation")
    print("\n" + "=" * 60)
    print()
    app.run(debug=True, host='0.0.0.0', port=5000)
