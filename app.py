from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
import os

app = Flask(__name__, static_folder='.', static_url_path='')
CORS(app)  # Enable CORS for all routes

# Mock Database (replace with MySQL later)
users_db = {}  # username -> {email, password}

MOCK_DB = {
    "categories": [
        {
            "id": 1, "name": "Information Technology", "description": "IT Infrastructure, Networking, Security", "icon": "💻",
            "who_can_take": "B.Tech/B.Sc/BCA students interested in computers, networking, and system administration.",
            "related_content": "Cybersecurity, Cloud Computing, Database Administration."
        },
        {
            "id": 2, "name": "Software Engineering", "description": "Development, Programming, System Design", "icon": "👨‍💻",
            "who_can_take": "Computer Science graduates, coding bootcamp alumni, self-taught developers.",
            "related_content": "Web Development, Mobile App Dev, Full Stack Engineering, DevOps."
        },
        {
            "id": 3, "name": "Medical", "description": "Healthcare, Diagnostics, Medical Technology", "icon": "🏥",
            "who_can_take": "PCB Science students, aspiring doctors, nurses, and medical researchers.",
            "related_content": "Surgery, Pediatrics, Biomedical Engineering, Pharmacology."
        },
        {
            "id": 4, "name": "Business", "description": "Management, Marketing, Finance", "icon": "📊",
            "who_can_take": "BBA/MBA graduates, commerce students, and aspiring entrepreneurs.",
            "related_content": "Investment Banking, Human Resources, Supply Chain Management."
        },
        {
            "id": 5, "name": "Data Scientist", "description": "Analytics, Machine Learning, AI", "icon": "📈",
            "who_can_take": "Students with strong math, statistics, and programming skills (B.Tech, B.Sc Math).",
            "related_content": "Artificial Intelligence, Deep Learning, Business Analytics, Data Engineering."
        },
        {
            "id": 6, "name": "Digital Marketing", "description": "SEO, Social Media, Content Strategy", "icon": "📱",
            "who_can_take": "Creative thinkers, communication majors, and marketing enthusiasts.",
            "related_content": "Copywriting, Affiliate Marketing, Brand Management, Product Marketing."
        },
        {
            "id": 7, "name": "Architecture", "description": "Building Design, Urban Planning", "icon": "🏛️",
            "who_can_take": "B.Arch students, creative individuals with an eye for structural design and physics.",
            "related_content": "Interior Design, Civil Engineering, Landscape Architecture."
        },
        {
            "id": 8, "name": "Graphic Design", "description": "Visual Communication, UI/UX", "icon": "🎨",
            "who_can_take": "Artists, B.Des students, and creative minds who enjoy visual storytelling.",
            "related_content": "Web Design, Animation, Illustration, Product Design."
        },
        {
            "id": 9, "name": "Law", "description": "Legal Practice, Corporate Law, Judiciary", "icon": "⚖️",
            "who_can_take": "LLB students, advocates, and those interested in justice and policy making.",
            "related_content": "Criminal Law, Intellectual Property, Paralegal Studies."
        }
    ],
    "roadmaps": {
        "1": [  # Information Technology
            {"step": 1, "title": "CompTIA A+ & Fundamentals", "desc": "Learn computer hardware, software troubleshooting, and basic IT concepts", "resources": ["https://www.youtube.com/watch?v=xxxx", "https://www.comptia.org/certifications/a"]},
            {"step": 2, "title": "Networking (CCNA)", "desc": "Understand network protocols, routing, switching, and network security", "resources": ["https://www.youtube.com/watch?v=xxxx", "https://www.netacad.com/courses/networking/ccna"]},
            {"step": 3, "title": "Security Basics", "desc": "Learn cybersecurity fundamentals, ethical hacking basics", "resources": ["https://www.youtube.com/watch?v=xxxx", "https://www.cybrary.it/course/security"]},
            {"step": 4, "title": "Cloud Computing", "desc": "AWS, Azure, or Google Cloud platform basics", "resources": ["https://aws.amazon.com/training/", "https://learn.microsoft.com/en-us/training/azure/"]}
        ],
        "2": [  # Software Engineering
            {"step": 1, "title": "Learn Programming Basics", "desc": "Python, Java, or JavaScript fundamentals", "resources": ["https://www.youtube.com/watch?v=xxxx", "https://www.codecademy.com"]},
            {"step": 2, "title": "Data Structures & Algorithms", "desc": "Arrays, Linked Lists, Trees, Sorting algorithms", "resources": ["https://leetcode.com", "https://www.geeksforgeeks.org/data-structures/"]},
            {"step": 3, "title": "Version Control", "desc": "Git and GitHub basics", "resources": ["https://www.youtube.com/watch?v=xxxx", "https://github.com"]},
            {"step": 4, "title": "Build Projects", "desc": "Create real-world applications", "resources": ["https://www.freecodecamp.org", "https://github.com"]},
            {"step": 5, "title": "System Design", "desc": "Learn scalability, microservices, architecture", "resources": ["https://www.youtube.com/watch?v=xxxx", "https://systemdesign.org"]}
        ],
        "3": [  # Medical
            {"step": 1, "title": "Biology Fundamentals", "desc": "Basic human anatomy and physiology", "resources": ["https://www.khanacademy.org/science/biology", "https://www.youtube.com/c/AnatomyZone"]},
            {"step": 2, "title": "Medical Terminology", "desc": "Learn medical vocabulary and terms", "resources": ["https://www.medicalterminology.com", "https://quizlet.com/subject/medical-terminology/"]},
            {"step": 3, "title": "Diagnostic Procedures", "desc": "Understanding medical tests and diagnosis", "resources": ["https://www.youtube.com/watch?v=xxxx", "https://www.medicalnewstoday.com"]},
            {"step": 4, "title": "Healthcare Technology", "desc": "Medical devices, Health informatics", "resources": ["https://www.healthit.gov", "https://www.himss.org"]}
        ],
        "4": [  # Business
            {"step": 1, "title": "Business Fundamentals", "desc": "Basic business concepts and principles", "resources": ["https://www.khanacademy.org/economics-finance-domain", "https://www.investopedia.com"]},
            {"step": 2, "title": "Management Principles", "desc": "Leadership, team management, operations", "resources": ["https://www.coursera.org/business", "https://hbr.org"]},
            {"step": 3, "title": "Marketing Basics", "desc": "Marketing strategies and consumer behavior", "resources": ["https://www.khanacademy.org/economics-finance-domain/marketing", "https://www.marketingweek.com"]},
            {"step": 4, "title": "Financial Management", "desc": "Accounting, budgeting, financial analysis", "resources": ["https://www.coursera.org/learn/financial-management", "https://www.accountingcoach.com"]}
        ],
        "5": [  # Data Scientist
            {"step": 1, "title": "Mathematics & Statistics", "desc": "Linear algebra, calculus, probability", "resources": ["https://www.khanacademy.org/math", "https://www.coursera.org/specializations/mathematics-machine-learning"]},
            {"step": 2, "title": "Python for Data Science", "desc": "Pandas, NumPy, Matplotlib", "resources": ["https://www.datacamp.com/courses/intro-to-python-for-data-science", "https://www.youtube.com/watch?v=xxxx"]},
            {"step": 3, "title": "Machine Learning", "desc": "Supervised and unsupervised learning", "resources": ["https://www.coursera.org/learn/machine-learning", "https://www.tensorflow.org"]},
            {"step": 4, "title": "Data Visualization", "desc": "Tableau, PowerBI, seaborn", "resources": ["https://public.tableau.com", "https://www.youtube.com/watch?v=xxxx"]},
            {"step": 5, "title": "Big Data Tools", "desc": "SQL, Hadoop, Spark", "resources": ["https://www.mysql.com", "https://spark.apache.org"]}
        ],
        "6": [  # Digital Marketing
            {"step": 1, "title": "Marketing Fundamentals", "desc": "Digital marketing basics and strategy", "resources": ["https://www.hubspot.com/marketing-statistics", "https://moz.com/beginners-guide-to-marketing"]},
            {"step": 2, "title": "SEO & SEM", "desc": "Search engine optimization and marketing", "resources": ["https://developers.google.com/search/docs", "https://moz.com/learn/seo"]},
            {"step": 3, "title": "Social Media Marketing", "desc": "Facebook, Instagram, LinkedIn strategies", "resources": ["https://www.facebook.com/business/learn", "https://blog.hootsuite.com"]},
            {"step": 4, "title": "Content Marketing", "desc": "Blog writing, video content, email marketing", "resources": ["https://contentmarketinginstitute.com", "https://www.copyblogger.com"]},
            {"step": 5, "title": "Analytics & Tools", "desc": "Google Analytics, Facebook Ads Manager", "resources": ["https://analytics.google.com", "https://www.facebook.com/business/ads-manager"]}
        ],
        "7": [  # Architecture
            {"step": 1, "title": "Drawing & Design Basics", "desc": "Learn perspective drawing, sketching, and spatial visualization.", "resources": []},
            {"step": 2, "title": "Software Tools", "desc": "Master AutoCAD, SketchUp, and Revit.", "resources": []},
            {"step": 3, "title": "Building Codes", "desc": "Study zoning laws, safety regulations, and building codes.", "resources": []},
            {"step": 4, "title": "Portfolio", "desc": "Create a portfolio of design models and structural blueprints.", "resources": []}
        ],
        "8": [  # Graphic Design
            {"step": 1, "title": "Design Theory", "desc": "Learn color theory, typography, and composition layout.", "resources": []},
            {"step": 2, "title": "Adobe Suite", "desc": "Master Photoshop, Illustrator, and InDesign.", "resources": []},
            {"step": 3, "title": "UI/UX Basics", "desc": "Learn Figma or Adobe XD for web and mobile app design.", "resources": []},
            {"step": 4, "title": "Freelancing & Portfolio", "desc": "Build an online portfolio and learn to pitch to clients.", "resources": []}
        ],
        "9": [  # Law
            {"step": 1, "title": "Legal Foundations", "desc": "Understand constitutional law, contracts, and torts.", "resources": []},
            {"step": 2, "title": "Research & Writing", "desc": "Learn legal terminology, drafting, and case research.", "resources": []},
            {"step": 3, "title": "Internships (Clerkship)", "desc": "Gain hands-on experience by interning with an established advocate.", "resources": []},
            {"step": 4, "title": "Bar Examination", "desc": "Pass the state or national bar exam to practice legally.", "resources": []}
        ]
    }
}

# Serve main page
@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

# API: Get all categories
@app.route('/api/categories')
def get_categories():
    search = request.args.get('search', '').lower()
    if search:
        filtered = [cat for cat in MOCK_DB["categories"] if search in cat["name"].lower() or search in cat["description"].lower()]
        return jsonify(filtered)
    return jsonify(MOCK_DB["categories"])

# API: Get roadmap by category ID
@app.route('/api/roadmaps/<int:category_id>')
def get_roadmap(category_id):
    roadmap = MOCK_DB["roadmaps"].get(str(category_id))
    if roadmap:
        return jsonify(roadmap)
    return jsonify({"error": "Roadmap not found"}), 404

# API: Login
@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    username = data.get('username')
    password = data.get('password')
    
    user = users_db.get(username)
    if user and user["password"] == password:
        return jsonify({"success": True, "message": "Login successful", "user": {"username": username}})
    else:
        return jsonify({"success": False, "message": "Invalid username or password"}), 401

# API: Register
@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '').strip()

    if not username or not email or not password:
        return jsonify({"success": False, "message": "All fields are required"}), 400

    if username in users_db:
        return jsonify({"success": False, "message": "Username already taken"}), 409

    if any(u['email'] == email for u in users_db.values()):
        return jsonify({"success": False, "message": "Email already registered"}), 409

    users_db[username] = {
        "email": email,
        "password": password,
        "saved_careers": [],
        "completed_steps": []
    }
    print(f"User registered: {username} ({email})")
    return jsonify({"success": True, "message": "Registration successful"})

# API: Contact form
@app.route('/api/contact', methods=['POST'])
def contact():
    data = request.get_json()
    name = data.get('name')
    email = data.get('email')
    message = data.get('message')
    
    # Here you would send email or save to database
    print(f"Contact form received from {name} ({email}): {message}")
    return jsonify({"success": True, "message": "Message sent successfully!"})

# API: Resources for roadmap steps
@app.route('/api/resources/<int:category_id>/<int:step>')
def get_resources(category_id, step):
    roadmap = MOCK_DB["roadmaps"].get(str(category_id))
    if roadmap and step <= len(roadmap):
        resources = roadmap[step-1].get("resources", [])
        return jsonify(resources)
    return jsonify([])

# API: Get user's saved data
@app.route('/api/user/data', methods=['POST'])
def get_user_data():
    data = request.get_json() or {}
    username = data.get('username')
    user = users_db.get(username)
    if not user:
        return jsonify({"success": False, "message": "User not found"}), 404
    return jsonify({
        "success": True,
        "saved_careers": user.get("saved_careers", []),
        "completed_steps": user.get("completed_steps", [])
    })

# API: Save a career
@app.route('/api/user/save', methods=['POST'])
def save_career():
    data = request.get_json() or {}
    username = data.get('username')
    category_id = data.get('category_id')
    user = users_db.get(username)
    if not user:
        return jsonify({"success": False, "message": "User not found"}), 404
    saved = user.setdefault("saved_careers", [])
    if category_id not in saved:
        saved.append(category_id)
    return jsonify({"success": True, "saved_careers": saved})

# API: Unsave a career
@app.route('/api/user/unsave', methods=['POST'])
def unsave_career():
    data = request.get_json() or {}
    username = data.get('username')
    category_id = data.get('category_id')
    user = users_db.get(username)
    if not user:
        return jsonify({"success": False, "message": "User not found"}), 404
    saved = user.setdefault("saved_careers", [])
    if category_id in saved:
        saved.remove(category_id)
    return jsonify({"success": True, "saved_careers": saved})

# API: Mark step complete
@app.route('/api/user/complete', methods=['POST'])
def complete_step():
    data = request.get_json() or {}
    username = data.get('username')
    step_key = data.get('step_key')
    user = users_db.get(username)
    if not user:
        return jsonify({"success": False, "message": "User not found"}), 404
    steps = user.setdefault("completed_steps", [])
    if step_key not in steps:
        steps.append(step_key)
    return jsonify({"success": True, "completed_steps": steps})

# API: Unmark step complete
@app.route('/api/user/uncomplete', methods=['POST'])
def uncomplete_step():
    data = request.get_json() or {}
    username = data.get('username')
    step_key = data.get('step_key')
    user = users_db.get(username)
    if not user:
        return jsonify({"success": False, "message": "User not found"}), 404
    steps = user.setdefault("completed_steps", [])
    if step_key in steps:
        steps.remove(step_key)
    return jsonify({"success": True, "completed_steps": steps})

# Serve static files (moved to the end to prevent shadowing API routes)
@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('.', path)

if __name__ == '__main__':
    print("🚀 Career Guidance API running on http://127.0.0.1:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
