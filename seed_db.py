import os
import django

# Set the settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'portfolio_project.settings')
django.setup()

from bio.models import Bio
from education.models import Education
from skills.models import Skill
from experience.models import Experience
from projects.models import Project

def seed_database():
    print("Clearing existing database records...")
    Bio.objects.all().delete()
    Education.objects.all().delete()
    Skill.objects.all().delete()
    Experience.objects.all().delete()
    Project.objects.all().delete()

    print("Seeding Bio data...")
    bio = Bio.objects.create(
        name="Hassan Afzal",
        job_title="Mobile Application Developer & Full-Stack Engineer",
        profile_picture="bio/profile_pic.png",
        description="I am a forward-thinking Full-Stack Developer specializing in building high-performance web and mobile applications leveraging modern development ecosystems. Beyond core development, I bridge the gap between software engineering and automation by designing advanced, event-driven pipelines with n8n to optimize system efficiency. I thrive on deep-dive technical problem-solving, possessing a strong knack for diagnosing complex software bottlenecks, managing lower-level system configurations, and implementing robust error-handling mechanisms that ensure rock-solid application stability.",
        about_me="I am a passionate computer science student focused on software engineering and web technologies. I enjoy building dynamic, responsive, and robust web applications with modern backend integrations. My current academic pursuits involve Compiler Construction, Database Management, and Machine Learning. I aim to write clean, optimized, and documentable code.",
        email="F2023266312@umt.edu.pk",
        phone="0301-8448625",
        city="Lahore",
        github_url="https://github.com/hassanafzal",
        linkedin_url="https://linkedin.com/in/hassanafzal",
        university="University of Management & Technology (UMT), Lahore",
        degree_program="BS CS (6th Semester)",
        status="Available for Internships"
    )

    print("Seeding Education data...")
    Education.objects.create(
        degree="Bachelor of Science in Computer Science (BSCS) — 3rd Year",
        institution="University of Management & Technology (UMT), Lahore",
        start_date="2023",
        end_date="Present",
        description="Focus: Advanced software engineering, mobile architecture, full-stack web technologies, and intelligent automation systems.",
        order=1
    )
    Education.objects.create(
        degree="Higher Secondary School Certificate (Intermediate) — Pre-Medical",
        institution="KIPS College, Ameer Chowk, Lahore",
        start_date="2021",
        end_date="2023",
        description="Academic Excellence: Part I: 460 / 505 Marks | Part II (Overall): 990 / 1100 Marks. Key Takeaway: Demonstrated exceptional analytical skills and academic discipline, achieving top-tier marks before successfully transitioning into advanced computer science.",
        order=2
    )
    Education.objects.create(
        degree="Secondary School Certificate (Matriculation) — Biological Sciences",
        institution="KIPS School, 210-F, Johar Town, Lahore",
        start_date="2019",
        end_date="2021",
        description="Academic Excellence: 9th Grade: 472 / 505 Marks | 10th Grade (Overall): 998 / 1100 Marks.",
        order=3
    )

    print("Seeding Skills data...")
    # Mobile Development
    Skill.objects.create(name="React Native", category="Frontend", proficiency=90, icon="fa-brands fa-react")
    Skill.objects.create(name="Kotlin", category="Frontend", proficiency=85, icon="fa-brands fa-android")
    Skill.objects.create(name="Jetpack Compose", category="Frontend", proficiency=80, icon="fa-solid fa-mobile-screen")
    Skill.objects.create(name="Cross-Platform Architecture", category="Frontend", proficiency=88, icon="fa-solid fa-layer-group")
    
    # Web & Backend Development
    Skill.objects.create(name="Django (Python)", category="Backend", proficiency=90, icon="fa-solid fa-gears")
    Skill.objects.create(name="JavaScript", category="Languages", proficiency=85, icon="fa-brands fa-square-js")
    Skill.objects.create(name="HTML5 & CSS3", category="Languages", proficiency=95, icon="fa-brands fa-html5")
    Skill.objects.create(name="RESTful APIs", category="Backend", proficiency=88, icon="fa-solid fa-network-wired")
    
    # Automation & Intelligent Workflows
    Skill.objects.create(name="n8n Integration", category="Tools", proficiency=92, icon="fa-solid fa-shuffle")
    Skill.objects.create(name="Agentic AI Workflow Design", category="Tools", proficiency=88, icon="fa-solid fa-robot")
    Skill.objects.create(name="System Automation", category="Tools", proficiency=90, icon="fa-solid fa-bolt")
    
    # Creative Tech & 3D Modeling
    Skill.objects.create(name="Blender 3D Modeling", category="Languages", proficiency=85, icon="fa-solid fa-cube")
    Skill.objects.create(name="Material Shaders & Rendering", category="Languages", proficiency=80, icon="fa-solid fa-fill-drip")
    Skill.objects.create(name="Post-Production Compositing", category="Languages", proficiency=78, icon="fa-solid fa-wand-magic-sparkles")
    
    # E-Commerce Optimization
    Skill.objects.create(name="Amazon SEO & Keyword Research", category="Database", proficiency=85, icon="fa-solid fa-magnifying-glass-chart")
    Skill.objects.create(name="Strategy Optimization", category="Database", proficiency=80, icon="fa-solid fa-chart-line")

    print("Seeding Experience data...")
    Experience.objects.create(
        job_title="Mobile & Automation Software Engineer",
        company="Academic & Freelance Work",
        location="Lahore",
        start_date="2023",
        end_date="Present",
        description="Designed and deployed automated CV parsing pipelines and automated recruiter agents utilizing n8n. Code leaf-disease convolutional neural network diagnosticians. Developed weather biking score React Native apps and styled Blender render outputs.",
        is_current=True,
        order=1
    )

    print("Seeding Projects data...")
    # Project 1: HireFlow
    Project.objects.create(
        title="HireFlow — Autonomous AI Candidate Evaluation & Interviewing Agent",
        description="Designed and engineered an autonomous AI recruiter that completely streamlines the talent acquisition pipeline. The system dynamically parses and filters incoming CVs, extracts and evaluates candidate skills against job requirements, and hosts intelligent, automated interviews. It assigns quantitative scores to applicants, filtering out low-match candidates to present a highly curated, top-tier shortlist to HR managers and final interviewers.",
        technologies="n8n Workflow Automation, Agentic AI, Large Language Models (LLMs)",
        image="projects/project_hireflow.png",
        live_url="https://web-theta-swart-69.vercel.app/",
        github_url="https://github.com/hassanafzal/hireflow-ai-recruiter",
        order=1
    )
    
    # Project 2: AgroShield
    Project.objects.create(
        title="AgroShield — AI-Powered Plant Disease Diagnostic Platform",
        description="Developed an intelligent web application designed to identify agricultural crop diseases via computer vision. Users upload an image of an infected plant leaf, and the core image classification model instantly diagnoses the specific crop disease. Going a step beyond pure detection, the system dynamically generates actionable treatment plans, recommending the exact botanical or chemical remedies required to cure the crop and preserve yield.",
        technologies="Python, Deep Learning/Computer Vision (CNNs), Web Frameworks, RESTful APIs",
        image="projects/project_agroshield.png",
        live_url="http://localhost:5000",
        github_url="https://github.com/hassanafzal/agroshield-leaf-diagnostics",
        order=2
    )
    
    # Project 3: Full-Stack Social Architecture
    Project.objects.create(
        title="Full-Stack Social Architecture — Production-Grade Instagram Clone",
        description="Architected a highly robust, pixel-perfect clone of Instagram to master complex, scalable web application workflows. The platform replicates core real-time functionalities of the native application, including dynamic user authentication, multimedia uploading and processing, interactive feed algorithms, instant messaging architectures, and real-time social engagement metrics (likes, comments, and follower logic).",
        technologies="Modern JavaScript Ecosystem, Frontend Frameworks, Backend API Architecture, Real-Time Database Management",
        image="projects/project_instagram.png",
        live_url="",
        github_url="https://github.com/hassanafzal/instagram-clone-architecture",
        order=3
    )

    # Project 4: Weather-Driven Biking "Ride Score" Engine
    Project.objects.create(
        title="Weather-Driven Biking \"Ride Score\" Engine",
        description="Developed a localized mobile application that leverages real-time meteorological data to calculate a dynamic, predictive 'Ride Score' for cyclists. The app assists users in determining optimal riding windows by analyzing complex weather variables like wind velocity, precipitation probability, and local temperatures.",
        technologies="React Native, Kotlin, Open-Source Weather APIs",
        image="projects/project_ridescore.png",
        live_url="",
        github_url="https://github.com/hassanafzal/weather-ride-score",
        order=4
    )
    
    # Project 5: Blender 3D Environmental Shaders
    Project.objects.create(
        title="Production-Grade Blender 3D Environmental Shaders & Compositing",
        description="Conceptualized and modeled highly detailed 3D environments, including a realistic dynamic ocean scene. Implemented advanced procedural material shaders, emission lighting setups, and post-production compositing utilizing the Glare and Lens Distortion nodes to achieve photorealistic rendering outputs.",
        technologies="Blender, Cycles Render Engine, Node Compositor",
        image="projects/project_blender_ocean.png",
        live_url="/media/projects/project_blender_ocean.mp4",
        github_url="https://github.com/hassanafzal/blender-3d-ocean-compositing",
        order=5
    )

    print("Database seeding completed successfully!")

if __name__ == '__main__':
    seed_database()
