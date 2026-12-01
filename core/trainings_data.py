"""
Curriculum and Program Data for Industrial Trainings, Internships & Apprenticeships.
Maurya Technical Private Limited (Alambagh, Lucknow).

Hierarchical Structure:
Step 1: Course Duration / Time (6 Month Summer Training, Internship, 6 Month Winter Training, Apprenticeship)
Step 2: Branches (ME, CS/IT, EE, Civil, Fashion Design, Textile)
Step 3: Technologies & Live Projects (Python, AI, ML, Data Analytics, AutoCAD, SolidWorks, PLC SCADA, Revit, Fashion CAD, Textile CAD, etc.)
"""

import json

PROGRAMS_DATA = {
    '6-month-summer-training': {
        'id': '6-month-summer-training',
        'slug': '6-month-summer-training',
        'name': '6 Month Summer Training',
        'hindi_name': '6 माह समर ट्रेनिंग',
        'duration_label': '6 Months (Summer)',
        'default_duration': '6 Months',
        'badge': 'Summer Training 2026',
        'icon': 'fa-solid fa-sun',
        'theme_color': '#f59e0b',
        'theme_bg': '#fffbeb',
        'description': 'Comprehensive 6 Month Summer Industrial Training with live industry projects, daily practical lab sessions, and certified training letter.',
        'fee_estimate': '₹15,000 - ₹18,000',
        'benefits': [
            '6 Months Hands-on Practical Lab Sessions',
            'Live Project with Source Code & Documentation',
            'AKTU / BTEUP Summer Training Certificate',
            'Free Course Brochure & Study Notes'
        ]
    },
    'internship': {
        'id': 'internship',
        'slug': 'internship',
        'name': 'Internship',
        'hindi_name': 'इंडस्ट्रियल इंटर्नशिप',
        'duration_label': 'Internship Program',
        'default_duration': 'Internship',
        'badge': 'Live Client Internship',
        'icon': 'fa-solid fa-briefcase',
        'theme_color': '#0ea5e9',
        'theme_bg': '#f0f9ff',
        'description': 'Hands-on industrial internship working directly on client software, industrial CAD modeling, and hardware prototypes under senior project engineers.',
        'fee_estimate': '₹6,000 - ₹15,000',
        'benefits': [
            'Work directly on Client Production Repositories',
            'Sprint-based Agile Development & Mentorship',
            'MSME Registered Internship Credential',
            'Performance-based Pre-Placement Offer (PPO)'
        ]
    },
    '6-month-winter-training': {
        'id': '6-month-winter-training',
        'slug': '6-month-winter-training',
        'name': '6 Month Winter Training',
        'hindi_name': '6 माह विंटर ट्रेनिंग',
        'duration_label': '6 Months (Winter)',
        'default_duration': '6 Months',
        'badge': 'Winter Training Batch',
        'icon': 'fa-solid fa-snowflake',
        'theme_color': '#6366f1',
        'theme_bg': '#eef2ff',
        'description': 'Comprehensive 6 Month Winter Industrial Training with real-world industry problem statements, hands-on development, and official project report signing.',
        'fee_estimate': '₹15,000 - ₹18,000',
        'benefits': [
            '6 Months Intensive Practical Training Modules',
            'Daily 3 Hours Practical Computer & Design Lab',
            'Complete Synopsis & Project Report for University',
            'Official Winter Training Certificate'
        ]
    },
    'apprenticeship': {
        'id': 'apprenticeship',
        'slug': 'apprenticeship',
        'name': 'Apprenticeship',
        'hindi_name': 'अप्रेंटिसशिप प्रोग्राम',
        'duration_label': 'Apprenticeship Program',
        'default_duration': 'Apprenticeship',
        'badge': 'Govt & Industry Recognized',
        'icon': 'fa-solid fa-award',
        'theme_color': '#8b5cf6',
        'theme_bg': '#f5f3ff',
        'description': 'On-the-job industrial apprenticeship program under senior project leads, production floor practices, quality control, and national apprenticeship portal alignment.',
        'fee_estimate': 'Stipend / Nominal Reg Fee',
        'benefits': [
            'Real-world Industry Shop-floor & Software Sprint Training',
            'Industry Mentorship by Corporate Project Managers',
            'Official Industrial Apprenticeship Credential',
            'Direct Path to Permanent Junior Engineer Roles'
        ]
    }
}

BRANCHES_DATA = {
    'cs': {
        'id': 'cs',
        'slug': 'cs',
        'name': 'Computer Science & Engineering',
        'short_name': 'CS / IT',
        'hindi_name': 'कंप्यूटर साइंस व आईटी',
        'icon': 'fa-solid fa-laptop-code',
        'theme_color': '#6366f1',
        'badge_bg': '#e0e7ff',
        'badge_text': '#3730a3',
        'border_color': '#818cf8',
        'description': 'Software Development, Web Design, AI/ML, Data Analytics, Cloud & Cyber Security.'
    },
    'me': {
        'id': 'me',
        'slug': 'me',
        'name': 'Mechanical Engineering',
        'short_name': 'ME',
        'hindi_name': 'मैकेनिकल इंजीनियरिंग',
        'icon': 'fa-solid fa-gears',
        'theme_color': '#ea580c',
        'badge_bg': '#ffedd5',
        'badge_text': '#9a3412',
        'border_color': '#fb923c',
        'description': 'CAD/CAM Modeling, SolidWorks, CATIA, ANSYS FEA, CNC Programming & Robotics.'
    },
    'ee': {
        'id': 'ee',
        'slug': 'ee',
        'name': 'Electrical & Electronics',
        'short_name': 'EE / EEE',
        'hindi_name': 'इलेक्ट्रिकल इंजीनियरिंग',
        'icon': 'fa-solid fa-bolt',
        'theme_color': '#d97706',
        'badge_bg': '#fef3c7',
        'badge_text': '#92400e',
        'border_color': '#f59e0b',
        'description': 'PLC SCADA Automation, Embedded Systems & IoT, PCB Design, MATLAB & Solar.'
    },
    'ce': {
        'id': 'ce',
        'slug': 'ce',
        'name': 'Civil Engineering',
        'short_name': 'CE',
        'hindi_name': 'सिविल इंजीनियरिंग',
        'icon': 'fa-solid fa-building-columns',
        'theme_color': '#059669',
        'badge_bg': '#d1fae5',
        'badge_text': '#065f46',
        'border_color': '#34d399',
        'description': 'AutoCAD Civil, Revit Architecture (BIM), STAAD Pro Structural Design & Total Station.'
    },
    'fdgt': {
        'id': 'fdgt',
        'slug': 'fdgt',
        'name': 'Fashion Design & Garment Tech',
        'short_name': 'FDGT',
        'hindi_name': 'फैशन डिजाइन एवं गारमेंट टेक्नोलॉजी',
        'icon': 'fa-solid fa-shirt',
        'theme_color': '#db2777',
        'badge_bg': '#fce7f3',
        'badge_text': '#9d174d',
        'border_color': '#f472b6',
        'description': 'Fashion CAD, Digital Illustration, Pattern Making, Garment Construction & Styling.'
    },
    'td': {
        'id': 'td',
        'slug': 'td',
        'name': 'Textile Design',
        'short_name': 'TD',
        'hindi_name': 'टेक्सटाइल डिजाइन',
        'icon': 'fa-solid fa-scroll',
        'theme_color': '#0891b2',
        'badge_bg': '#cffafe',
        'badge_text': '#155e75',
        'border_color': '#22d3ee',
        'description': 'Textile CAD, Jacquard & Dobby Weaving, Fabric Printing, Dyeing & Yarn Science.'
    }
}

TECHNOLOGIES_DATA = {
    'cs': [
        {
            'id': 'python-web-design',
            'slug': 'python-web-design',
            'title': 'Python Full Stack Web Design',
            'hindi_title': 'पायथन एवं वेब डेवलपमेंट लाइव प्रोजेक्ट ट्रेनिंग',
            'icon': 'fab fa-python',
            'category': 'Web & Software Development',
            'highlight': 'Most Popular Industry Course',
            'short_desc': 'Complete full-stack web application development using Python 3, Django 5 framework, REST APIs, HTML5/Bootstrap 5 frontend, and PostgreSQL/MySQL database with live cloud hosting.',
            'modules': [
                'Python Core: Data Types, OOPs, File I/O, Generators, Exception Handling & Virtual Environments',
                'Frontend Architecture: HTML5, CSS3, Flexbox/Grid, Bootstrap 5, JavaScript DOM & Fetch API',
                'Django Web Framework: MVC/MVT Architecture, ORM, Models, Views, Forms, Admin Customization',
                'RESTful Web Services: Django REST Framework (DRF), JSON Serialization, Token Authentication',
                'Database & SQL: PostgreSQL / MySQL Schema Design, CRUD Operations, Indexing & Query Optimization',
                'Git, GitHub, CI/CD, Deployment on Vercel/Render/AWS & Production Security Settings'
            ],
            'tools': ['Python 3.12', 'Django 5', 'PostgreSQL', 'JavaScript', 'Bootstrap 5', 'Git & GitHub', 'VS Code', 'Postman'],
            'projects': [
                'Full-Featured E-Commerce Portal with Razorpay Payment Gateway & Order Tracking',
                'Institute & Student ERP Management System with Attendance & Fee Generation',
                'Real-Time Job Portal & Resume Filtering Engine with Automated Email Alerts'
            ],
            'career_roles': ['Python Full Stack Developer', 'Django Backend Engineer', 'Software Trainee', 'Web Application Specialist'],
            'duration_info': '45 Days (Summer/Winter) / 6 Months (Full Internship & Apprenticeship)'
        },
        {
            'id': 'artificial-intelligence',
            'slug': 'artificial-intelligence',
            'title': 'Artificial Intelligence (AI) & Deep Learning',
            'hindi_title': 'आर्टिफिशियल इंटेलिजेंस (AI) एवं डीप लर्निंग',
            'icon': 'fas fa-brain',
            'category': 'Next-Gen Artificial Intelligence',
            'highlight': 'High Industry Demand 2026',
            'short_desc': 'Master Generative AI, Large Language Models (LLMs), Prompt Engineering, Neural Networks with PyTorch, Computer Vision with OpenCV, and intelligent autonomous agents.',
            'modules': [
                'Foundations of Modern AI: Search Algorithms, Heuristics, Knowledge Representation & Logic',
                'Mathematics for AI: Linear Algebra, Calculus, Probability, Vectors, Tensors & Gradient Descent',
                'Artificial Neural Networks (ANN): Perceptrons, Multi-Layer Perceptrons, Backpropagation & Loss Functions',
                'Convolutional Neural Networks (CNN): Computer Vision, Image Classification, Object Detection with OpenCV',
                'Recurrent Neural Networks (RNN & LSTM) & Transformers: Sequence Models, Self-Attention & NLP',
                'Generative AI & LLM Systems: OpenAI API, Hugging Face, LangChain, RAG Pipelines & AI Web Apps'
            ],
            'tools': ['PyTorch', 'TensorFlow', 'OpenCV', 'Hugging Face', 'LangChain', 'Python AI Libs', 'Jupyter Lab', 'Google Colab'],
            'projects': [
                'Real-Time Facial Recognition & Smart Attendance Monitoring System with OpenCV',
                'AI Knowledge Assistant with Retrieval-Augmented Generation (RAG) using LangChain & Vector DB',
                'Automated Medical X-Ray Disease Detection and Diagnostic Classification Model'
            ],
            'career_roles': ['AI Engineer', 'Deep Learning Specialist', 'Computer Vision Developer', 'AI Prompt Engineer'],
            'duration_info': '45 Days Fast-Track / 6 Months Intensive Industrial Training'
        },
        {
            'id': 'machine-learning',
            'slug': 'machine-learning',
            'title': 'Machine Learning (ML) & Predictive Modeling',
            'hindi_title': 'मशीन लर्निंग (ML) एवं प्रेडिक्टिव एनालिटिक्स',
            'icon': 'fas fa-robot',
            'category': 'Data Science & Machine Learning',
            'highlight': 'Core Engineering Domain',
            'short_desc': 'Hands-on practical training covering supervised and unsupervised algorithms, mathematical intuition, Scikit-Learn pipelines, feature engineering, and real-world predictive models.',
            'modules': [
                'Data Preprocessing & Exploratory Data Analysis (EDA) with Pandas, NumPy, Matplotlib & Seaborn',
                'Supervised Learning: Linear Regression, Logistic Regression, Polynomial Fitting & Regularization (L1/L2)',
                'Classification Algorithms: Decision Trees, Random Forests, Support Vector Machines (SVM) & Naive Bayes',
                'Ensemble Methods & Boosting: Gradient Boosting, XGBoost, LightGBM, Hyperparameter Tuning & Cross-Validation',
                'Unsupervised Learning: K-Means Clustering, Hierarchical Clustering, PCA Dimensionality Reduction',
                'Model Deployment: Building REST API Endpoints with Flask/FastAPI & Containerizing with Docker'
            ],
            'tools': ['Scikit-Learn', 'Pandas', 'NumPy', 'Seaborn', 'Matplotlib', 'FastAPI', 'Docker', 'Streamlit'],
            'projects': [
                'House Price & Real Estate Valuation Predictor with Multi-Variable Regression',
                'Credit Card Fraud Detection & Financial Anomaly Classifier with Imbalanced Datasets',
                'Customer Churn Prediction & Retention Analytics Dashboard with XGBoost'
            ],
            'career_roles': ['Machine Learning Engineer', 'Predictive Modeler', 'Data Scientist Trainee', 'Quantitative Analyst'],
            'duration_info': '45 Days / 6 Months with Live Industry Dataset'
        },
        {
            'id': 'data-analytics',
            'slug': 'data-analytics',
            'title': 'Data Analytics & Business Intelligence',
            'hindi_title': 'डेटा एनालिटिक्स एवं बिजनेस इंटेलिजेंस (Power BI / SQL)',
            'icon': 'fas fa-chart-line',
            'category': 'Analytics & Business Intelligence',
            'highlight': 'High Placement Ratio',
            'short_desc': 'Transform raw enterprise data into actionable business dashboards using SQL queries, Advanced Excel formulas, Power BI interactive reports, Tableau, and Python data wrangling.',
            'modules': [
                'Advanced Microsoft Excel: XLOOKUP, INDEX/MATCH, Dynamic Arrays, Pivot Tables, Macros & Power Query',
                'Relational Database & SQL: Complex Joins, Window Functions, CTEs, Aggregations, Stored Procedures',
                'Python for Data Analytics: Data Wrangling, Cleaning Missing Values, Outlier Handling with Pandas',
                'Data Visualization: Matplotlib, Seaborn, Interactive Plotly Graphs & Statistical Charts',
                'Microsoft Power BI: DAX Measures, Power BI Service, KPI Cards, Drill-Throughs & Executive Dashboards',
                'Tableau Desktop: Stories, Calculated Fields, Geospatial Maps & Business Decision Case Studies'
            ],
            'tools': ['Power BI', 'SQL Server / MySQL', 'Advanced Excel', 'Tableau', 'Python Pandas', 'Power Query', 'DAX'],
            'projects': [
                'Corporate Sales & Revenue Performance Power BI Dashboard with Real-Time KPI Tracking',
                'Banking Customer Credit Risk & Loan Portfolio Analysis using Advanced SQL Queries',
                'Healthcare Patient Admission & Hospital Resource Utilization Analytics Report'
            ],
            'career_roles': ['Data Analyst', 'Business Intelligence (BI) Developer', 'SQL Developer', 'MIS Executive'],
            'duration_info': '45 Days (Summer/Winter) / 6 Months (Industrial Apprenticeship)'
        },
        {
            'id': 'mern-stack-development',
            'slug': 'mern-stack-development',
            'title': 'Full Stack Web Development (MERN Stack)',
            'hindi_title': 'फुल स्टैक वेब डेवलपमेंट (React.js, Node.js, Express & MongoDB)',
            'icon': 'fab fa-react',
            'category': 'Full-Stack Modern Web',
            'highlight': 'High Salary Potential',
            'short_desc': 'Build scalable, modern single-page applications (SPA) using MongoDB NoSQL, Express.js microservices, React.js with hooks/Redux Toolkit, and Node.js backend runtime.',
            'modules': [
                'Modern ES6+ JavaScript: Promises, Async/Await, Destructuring, Closures, Modules & Event Loop',
                'React.js Essentials: Components, Props, State, Hooks (useState, useEffect, useContext), Custom Hooks',
                'Advanced React: Redux Toolkit State Management, React Router v6, Tailwind CSS & DaisyUI',
                'Node.js & Express.js: Event-Driven Architecture, Middleware, RESTful API Routes, Error Handling',
                'MongoDB Database: Schema Modeling with Mongoose, Aggregation Pipelines, Indexing & Atlas Cloud',
                'Authentication & Security: JWT Tokens, Bcrypt Password Hashing, CORS, Protected Routes & Vercel Deploy'
            ],
            'tools': ['React 18', 'Node.js', 'Express.js', 'MongoDB Atlas', 'Tailwind CSS', 'Redux Toolkit', 'Postman', 'Git'],
            'projects': [
                'Collaborative Kanban Project Management Tool (Trello Clone) with Drag-and-Drop & Sockets',
                'Real-Time Group Chat Application with WebSockets, File Sharing & Message Notifications',
                'Multi-Vendor Online Marketplace with Cart, Checkout & Stripe Payment Gateway'
            ],
            'career_roles': ['MERN Stack Developer', 'Frontend React Engineer', 'Node.js Backend Developer', 'Web Consultant'],
            'duration_info': '45 Days / 6 Months Comprehensive Training'
        },
        {
            'id': 'cyber-security',
            'slug': 'cyber-security',
            'title': 'Cyber Security & Ethical Hacking',
            'hindi_title': 'साइबर सिक्योरिटी एवं एथिकल हैकिंग',
            'icon': 'fas fa-shield-halved',
            'category': 'Network & Information Security',
            'highlight': 'Critical Defense Skill',
            'short_desc': 'Learn network defense, penetration testing, ethical hacking techniques, vulnerability assessment, cryptography, and server hardening on simulated offensive/defensive lab environments.',
            'modules': [
                'Networking & Protocols: TCP/IP, OSI Layers, Subnetting, DNS, DHCP, Wireshark Packet Inspection',
                'Linux Fundamentals for Hackers: Bash Scripting, Permissions, Cron, Process Management & Kali Linux Tools',
                'Reconnaissance & Footprinting: Nmap Port Scanning, Shodan, OSINT Framework, DNS Enumeration',
                'Web Application Security: OWASP Top 10, SQL Injection, XSS, CSRF, Directory Traversal, Burp Suite Pro',
                'System Hacking & Metasploit: Exploit Payloads, Privilege Escalation, Password Cracking with John/Hashcat',
                'Digital Forensics, Incident Response, Cryptography (RSA/AES) & Network Firewalls/IDS/IPS'
            ],
            'tools': ['Kali Linux', 'Burp Suite', 'Wireshark', 'Nmap', 'Metasploit', 'OWASP ZAP', 'Hydra', 'Nessus'],
            'projects': [
                'Automated Web Vulnerability Scanner & OWASP Compliance Auditing Report Generator',
                'Secure Corporate Network Penetration Test Simulation with Firewall Rule Hardening',
                'Malware Sandbox Analysis & Memory Forensic Investigation on Compromised Windows System'
            ],
            'career_roles': ['Ethical Hacker / Penetration Tester', 'SOC Analyst L1', 'Cyber Security Engineer', 'Network Security Admin'],
            'duration_info': '45 Days / 6 Months Hands-on Practical Lab'
        },
        {
            'id': 'java-full-stack',
            'slug': 'java-full-stack',
            'title': 'Java Enterprise Full Stack Development',
            'hindi_title': 'जावा एंटरप्राइज फुल स्टैक (Spring Boot & Microservices)',
            'icon': 'fab fa-java',
            'category': 'Enterprise Software Development',
            'highlight': 'MNC Hiring Favorite',
            'short_desc': 'Enterprise software engineering using Core & Advanced Java 21, Spring Boot, Spring Security, Hibernate ORM, Microservices architecture, and MySQL integration.',
            'modules': [
                'Core Java 21: OOPs, Exception Handling, Collections Framework, Multithreading, Streams & Lambdas',
                'Database Connectivity: JDBC Architecture, Connection Pooling, PreparedStatements & MySQL Transactions',
                'Spring Framework Core: Dependency Injection (DI), Inversion of Control (IoC), Spring Beans & AOP',
                'Spring Boot 3: Auto-Configuration, Spring Data JPA, Hibernate ORM, RESTful API Controllers',
                'Security & Microservices: JWT Authentication, Eureka Discovery Server, API Gateway, Resilience4j',
                'Frontend Integration: Connecting Spring Boot APIs with React.js UI, Maven Build & Dockerization'
            ],
            'tools': ['Java 21', 'Spring Boot 3', 'Hibernate', 'MySQL', 'IntelliJ IDEA', 'Maven', 'Docker', 'Swagger'],
            'projects': [
                'Banking Transaction & Microservices System with Account Ledger & Real-Time Balance Transfer',
                'Hospital Patient Management System with Doctor Appointment Booking & Prescription Generator',
                'Enterprise Inventory & Supply Chain Tracking Engine with Automated Invoicing'
            ],
            'career_roles': ['Java Software Engineer', 'Spring Boot Backend Developer', 'Enterprise Java Consultant'],
            'duration_info': '45 Days / 6 Months Industrial Curriculum'
        },
        {
            'id': 'cloud-devops',
            'slug': 'cloud-devops',
            'title': 'Cloud Computing & DevOps Engineering',
            'hindi_title': 'क्लाउड कंप्यूटिंग (AWS) एवं डेवऑप्स (DevOps) इंजीनियरिंग',
            'icon': 'fas fa-cloud',
            'category': 'Cloud Infrastructure & Automation',
            'highlight': 'Highest Industry Growth',
            'short_desc': 'Deploy, scale, and automate cloud infrastructure using Amazon Web Services (AWS), Docker containers, Kubernetes clustering, CI/CD automated deployment pipelines, and Linux server administration.',
            'modules': [
                'Linux Server Administration: SSH Keys, Bash Shell Scripting, Storage Management, Systemd Services',
                'AWS Core Services: EC2 Virtual Machines, VPC Networking, S3 Object Storage, RDS Database, IAM Roles',
                'Docker Containerization: Dockerfile Creation, Multi-stage Builds, Container Networking, Docker Compose',
                'Continuous Integration & Deployment (CI/CD): GitHub Actions Pipelines, Automated Testing & Releases',
                'Kubernetes Essentials: Pods, Deployments, Services, Ingress Controllers, ConfigMaps & Rolling Updates',
                'Monitoring & Infrastructure as Code (IaC): Terraform Basics, CloudWatch Metrics, Nginx Reverse Proxy'
            ],
            'tools': ['AWS (EC2, S3, RDS)', 'Docker', 'Kubernetes', 'GitHub Actions', 'Linux (Ubuntu)', 'Terraform', 'Nginx'],
            'projects': [
                'Zero-Downtime Microservices Deployment Pipeline on AWS EC2 with GitHub Actions & Docker',
                'Highly Available Auto-Scaling Web Cluster behind AWS Application Load Balancer (ALB)',
                'Automated Multi-Tier Infrastructure Provisioning using Terraform Scripts'
            ],
            'career_roles': ['DevOps Engineer', 'Cloud Infrastructure Associate', 'Site Reliability Engineer (SRE)', 'Linux Cloud Admin'],
            'duration_info': '45 Days (Summer/Winter) / 6 Months (Apprenticeship)'
        }
    ],

    'me': [
        {
            'id': 'autocad-mechanical',
            'slug': 'autocad-mechanical',
            'title': 'AutoCAD 2D Drafting & Production Blueprints',
            'hindi_title': 'ऑटोकैड मैकेनिकल ड्राफ्टिंग एवं प्रोडक्शन ड्राइंग्स',
            'icon': 'fas fa-drafting-compass',
            'category': 'Mechanical CAD / Drafting',
            'highlight': 'Core Engineering Essential',
            'short_desc': 'Master 2D mechanical drafting, orthographic projections, sectional views, Geometric Dimensioning & Tolerancing (GD&T), bill of materials (BOM), and production assembly sheets.',
            'modules': [
                'AutoCAD UI & Coordinate Systems: Absolute, Relative, Polar Coordinates, Precision Drawing Tools',
                '2D Geometry Creation: Lines, Polylines, Circles, Splines, Fillets, Chamfers, Offset & Trim Operations',
                'Layer Management & Standards: Line Types, Line Weights, Colors, Industry Standard Layer Conventions',
                'Geometric Dimensioning & Tolerancing (GD&T): Form, Orientation, Location, Runout Tolerances & Datum Symbols',
                'Assembly Drawings: Exploded Views, Bill of Materials (BOM), Part Numbering, Title Blocks & Scales',
                'Plotting & Printing Standards: Model Space vs Paper Space, Viewports, PDF Generation & Drawing Sign-off'
            ],
            'tools': ['AutoCAD Mechanical', 'Autodesk Design Review', 'GD&T Standards (ASME Y14.5)', 'DWG TrueView'],
            'projects': [
                'Complete Mechanical Flange Coupling & Gear Assembly Production Drawing with GD&T',
                'Automotive Engine Cylinder Head 2D Sectional Detail Sheet with Tolerance Stack-up',
                'Centrifugal Pump Casing & Impeller Fabrication Blueprint with Bill of Materials'
            ],
            'career_roles': ['CAD Draftsman', 'Mechanical Design Engineer Trainee', 'Production Planning Engineer'],
            'duration_info': '45 Days / 6 Months with Practical Drafting Lab'
        },
        {
            'id': 'solidworks-3d-modeling',
            'slug': 'solidworks-3d-modeling',
            'title': 'SolidWorks 3D Parametric Modeling & Assembly',
            'hindi_title': 'सॉलिडवर्क्स 3D मॉडलिंग, असेंबली एवं मोशन स्टडी',
            'icon': 'fas fa-cubes',
            'category': '3D CAD Modeling & Simulation',
            'highlight': 'Industry Gold Standard',
            'short_desc': '3D parametric solid modeling, advanced feature design, complex assembly constraints, sheet metal stamping, weldment frame design, and dynamic mechanism motion simulation.',
            'modules': [
                'Parametric Sketching: Geometric Constraints, Dimensions, Fully Defined Sketches & Relations',
                '3D Part Features: Extrude Boss/Cut, Revolve, Sweep, Loft, Ribs, Draft, Shell & Hole Wizard',
                'Advanced Surface & Hybrid Modeling: Boundary Surfaces, Knit Surfaces, Freeform & Fillet Blends',
                'Sheet Metal Workbench: Base Flanges, Edge Flanges, Hem, Miter Flange, Forming Tools & Flat Patterns',
                'Weldments & Structural Framing: Standard Structural Profiles, Gussets, End Caps & Cut Lists',
                'Assembly Modeling & Motion: Standard/Mechanical Mates, Gear/Cam Mates, Collision Detection, Render with PhotoView 360'
            ],
            'tools': ['SolidWorks 2024', 'SolidWorks Simulation', 'PhotoView 360', 'SolidWorks Motion'],
            'projects': [
                'Automotive 4-Cylinder Internal Combustion Engine Assembly with Piston-Crankshaft Motion Study',
                'Industrial Sheet Metal Electrical Enclosure Cabinet with CNC Punching Flat Pattern Export',
                'Robotic Arm 3-Axis Gripper Mechanism with Interference Checks & Dynamic Stress Verification'
            ],
            'career_roles': ['SolidWorks Design Engineer', 'Product Development Specialist', 'Tooling & Fixture Designer'],
            'duration_info': '45 Days / 6 Months Comprehensive Lab Work'
        },
        {
            'id': 'catia-v5-design',
            'slug': 'catia-v5-design',
            'title': 'CATIA V5 Automotive & Aerodynamic Surface Design',
            'hindi_title': 'कैटिया V5 ऑटोमोटिव एवं एयरोस्पेस सर्फेस डिजाइन',
            'icon': 'fas fa-car-side',
            'category': 'Automotive & Aerospace CAD',
            'highlight': 'Top Automotive MNC Demand',
            'short_desc': 'High-end class-A surface modeling, Generative Shape Design (GSD), Body-in-White (BIW) automotive sheet design, aerospace fuselage contours, and tooling draft analysis.',
            'modules': [
                'Part Design Workbench: Sketch-Based Features, Dress-Up Features, Boolean Operations & Multi-Body Modeling',
                'Generative Shape Design (GSD): Wireframe Curves, Splines, Extruded/Revolved/Swept Surfaces, Lofting',
                'Surface Operations & Filleting: Trim, Split, Join, Healing, Edge Fillet, Variable Radius, Chordal Fillet',
                'Class-A Surfacing Fundamentals: Curvature Continuity (G0, G1, G2, G3), Reflect Lines & Highlight Flow',
                'Automotive Body-in-White (BIW) Concepts: Flanges, Beads, Reinforcements, Spot Welding Locations',
                'Assembly Design & Drafting: Top-Down & Bottom-Up Assembly, Space Analysis, Clash Detection & 2D Sheets'
            ],
            'tools': ['CATIA V5-6R', 'Generative Shape Design (GSD)', 'DMU Kinematics', 'CATIA Part & Assembly'],
            'projects': [
                'Automotive Car Door Outer Body Panel & B-Pillar Class-A Surface Design with Draft Analysis',
                'Aerospace Aircraft Wing Airfoil Aerodynamic Lofted Surface with Internal Rib Spar Structure',
                'Automotive Side Rear-View Mirror Aerodynamic Casing with Split Line Surface Separation'
            ],
            'career_roles': ['CATIA Design Engineer', 'BIW Design Specialist', 'Automotive Styling CAD Modeler'],
            'duration_info': '45 Days Fast-Track / 6 Months Industrial Batch'
        },
        {
            'id': 'ansys-fea-cfd',
            'slug': 'ansys-fea-cfd',
            'title': 'ANSYS FEA Structural & CFD Thermal Simulation',
            'hindi_title': 'एन्सिस फाइनाइट एलिमेंट एनालिसिस (FEA) एवं फ्लूइड डायनामिक्स (CFD)',
            'icon': 'fas fa-chart-area',
            'category': 'Computer Aided Engineering (CAE)',
            'highlight': 'Advanced R&D Skill',
            'short_desc': 'Finite Element Analysis (FEA) for structural stress, deflection, modal resonance, and Computational Fluid Dynamics (CFD) for heat dissipation and aerodynamic fluid flow.',
            'modules': [
                'CAE Fundamentals: Discretization, Governing Differential Equations, Boundary Conditions, Meshing Theory',
                'Geometry Cleanup & Preparation: SpaceClaim / DesignModeler Simplification, Defeaturing & Mid-Surfacing',
                'Meshing Techniques: Tetrahedral vs Hexahedral Mesh, Inflation Layers, Convergence Checks & Mesh Metric Quality',
                'Static Structural Analysis: Von Mises Stress, Principal Stress, Total Deformation & Factor of Safety (FoS)',
                'Modal & Harmonic Vibration Analysis: Natural Frequencies, Mode Shapes & Resonance Risk Mitigation',
                'ANSYS Fluent CFD Basics: Fluid Flow Simulation, Pressure Drop, Heat Transfer in Heat Exchangers'
            ],
            'tools': ['ANSYS Workbench', 'ANSYS Mechanical', 'ANSYS Fluent CFD', 'SpaceClaim Geometry'],
            'projects': [
                'Automotive Disc Brake Rotor Structural Stress & Thermal Dissipation Transient Analysis',
                'Connecting Rod Static Tensile & Compressive Fatigue Life Simulation under Peak Gas Pressure',
                'Internal Fluid Flow & Pressure Drop Simulation in Venturi Meter & Control Valve'
            ],
            'career_roles': ['CAE / FEA Analysis Engineer', 'Simulation Specialist', 'Thermal Analyst Trainee'],
            'duration_info': '45 Days / 6 Months with Practical Computing Lab'
        },
        {
            'id': 'cnc-vmc-mastercam',
            'slug': 'cnc-vmc-mastercam',
            'title': 'CNC / VMC Programming & Mastercam Simulation',
            'hindi_title': 'सीएनसी / वीएमसी मशीन प्रोग्रामिंग एवं मास्टरकैम',
            'icon': 'fas fa-industry',
            'category': 'Manufacturing & CNC Technology',
            'highlight': 'Direct Workshop Ready',
            'short_desc': 'Manual G-code & M-code part programming for CNC Lathe and Vertical Machining Centers (VMC), toolpath generation using Mastercam, canned cycles, and machine zero offsets.',
            'modules': [
                'CNC Machine Architecture: Axis Conventions (X, Y, Z), Spindle Drives, Tool Turrets & Machine Zero (G54-G59)',
                'Manual G & M Codes: Linear Interpolation (G01), Circular (G02/G03), Rapid (G00), Tool Length Offsets (G43)',
                'Canned Cycles for Turning: Turning Cycle (G71), Facing (G72), Threading (G76), Grooving (G75)',
                'VMC Milling Cycles: Drilling (G81), Peck Drilling (G83), Tapping (G84), Pocket Milling & Contouring',
                'Mastercam 2D & 3D Toolpaths: Facing, Pocketing, Dynamic Milling, Lead In/Out, Feed & Speed Calculations',
                'Machine Simulation, Collision Verification, G-Code Post-Processing & CNC Controller Setup (Fanuc/Siemens)'
            ],
            'tools': ['Mastercam 2024', 'Fanuc CNC Simulator', 'SwanSoft CNC Simulation', 'G-Code Editors'],
            'projects': [
                'Multi-Step Shaft Turning with External Metric Thread Cutting & Grooving CNC Program',
                'Complex 3D Mold Cavity VMC Milling Toolpath Generation with Mastercam Simulation',
                'Production Job Flange Drilling & Helical Bore Hole Milling Operation with Canned Cycles'
            ],
            'career_roles': ['CNC Programmer', 'VMC Machine Operator & Setter', 'CAM Toolpath Engineer', 'Production Trainee'],
            'duration_info': '45 Days (Summer/Winter) / 6 Months (Shop-Floor Apprenticeship)'
        },
        {
            'id': 'robotics-mechatronics',
            'slug': 'robotics-mechatronics',
            'title': 'Robotics, Mechatronics & Industrial Automation',
            'hindi_title': 'रोबोटिक्स, मेकाट्रॉनिक्स एवं इंडस्ट्रियल ऑटोमेशन',
            'icon': 'fas fa-robot',
            'category': 'Mechatronics & Robotics',
            'highlight': 'Industry 4.0 Transformation',
            'short_desc': 'Industrial robotic arm kinematics, pneumatic & hydraulic directional control valves, PLC-to-actuator interfacing, sensor integration, and automated assembly line workcells.',
            'modules': [
                'Introduction to Industrial Robotics: Cartesian, SCARA, Articulated Robotic Arms & Degrees of Freedom (DoF)',
                'Kinematics & End-Effectors: Forward/Inverse Kinematics, Gripper Design, Payload Calculations & Reach Studies',
                'Industrial Pneumatics & Hydraulics: Double-Acting Cylinders, 5/2 & 4/3 Solenoid Valves, Pressure Regulators',
                'Electro-Pneumatic Circuit Design: Relay Logic, Limit Switches, Reed Switches & Sequence Control',
                'Sensor Interfacing: Inductive/Capacitive Proximity Sensors, Photoelectric Sensors, Encoders & Vision Systems',
                'Robotics Workcell Simulation: Pick-and-Place Trajectories, Cycle Time Optimization & Safety Interlocks'
            ],
            'tools': ['FluidSIM Pneumatics', 'RoboDK Robot Simulation', 'Arduino / PLC Interface', 'SolidWorks Robotics'],
            'projects': [
                'Automated 3-Axis Electro-Pneumatic Sorting & Packaging Workcell with Proximity Detection',
                'Articulated Industrial Robot Arm Pick-and-Place Path Simulation with Collision Avoidance in RoboDK',
                'Automated Material Handling Conveyor Belt System with Emergency E-Stop Safety Logic'
            ],
            'career_roles': ['Robotics Engineer Trainee', 'Mechatronics Automation Specialist', 'Plant Maintenance Engineer'],
            'duration_info': '45 Days / 6 Months Industrial Project'
        },
        {
            'id': '3d-printing-prototyping',
            'slug': '3d-printing-prototyping',
            'title': '3D Printing, Rapid Prototyping & Reverse Engineering',
            'hindi_title': '3D प्रिंटिंग, रैपिड प्रोटोटाइपिंग एवं रिवर्स इंजीनियरिंग',
            'icon': 'fas fa-print',
            'category': 'Additive Manufacturing & Prototyping',
            'highlight': 'Innovative Product Design',
            'short_desc': 'Hands-on additive manufacturing using FDM 3D printers, slicer parameter optimization (Cura/PrusaSlicer), 3D scanning mesh reconstruction, reverse engineering, and prototype testing.',
            'modules': [
                'Additive Manufacturing Fundamentals: FDM, SLA, SLS Technologies, Layer Adhesion & Infill Patterns',
                'Design for Additive Manufacturing (DFAM): Overhangs, Support Structures, Wall Thickness, Tolerances',
                'Slicing Software Optimization: UltiMaker Cura / PrusaSlicer Settings, Layer Height, Print Speed & Temperature',
                'Material Science for 3D Printing: PLA, ABS, PETG, TPU Flexible Filaments, Shrinkage & Warping Mitigation',
                '3D Scanning & Mesh Reconstruction: Point Cloud Data Processing, STL Surface Repair in MeshMixer',
                'Reverse Engineering CAD Reconstruction: Converting Scanned Meshes to Parametric SolidWorks CAD Models'
            ],
            'tools': ['UltiMaker Cura', 'PrusaSlicer', 'MeshMixer', 'Creality FDM 3D Printers', 'SolidWorks CAD'],
            'projects': [
                'Design, Slicing and Physical FDM 3D Printing of Functional Drone Propeller & Motor Mount',
                'Reverse Engineering of a Broken Industrial Gear: 3D Scanning to Parametric CAD & Rapid Prototype',
                'Custom Ergonomic Medical Hand Splint Orthotic Prototype with Flexible TPU Material'
            ],
            'career_roles': ['3D Printing Specialist', 'Rapid Prototyping Engineer', 'Reverse Engineering CAD Specialist'],
            'duration_info': '45 Days / 6 Months Lab Based Training'
        }
    ],

    'ee': [
        {
            'id': 'plc-scada-automation',
            'slug': 'plc-scada-automation',
            'title': 'PLC & SCADA Industrial Automation',
            'hindi_title': 'पीएलसी एवं स्काडा इंडस्ट्रियल ऑटोमेशन लाइव ट्रेनिंग',
            'icon': 'fas fa-microchip',
            'category': 'Industrial Automation & Controls',
            'highlight': 'Core Electrical Industry Demand',
            'short_desc': 'Hands-on programming of Siemens S7-1200 / Allen Bradley PLCs using Ladder Logic, Wonderware InTouch SCADA HMI screen design, VFD speed control, and industrial networking (Modbus/Profinet).',
            'modules': [
                'Industrial Automation Architecture: Sensors, Transmitters, Relays, Contactors, Motor Starters (DOL/Star-Delta)',
                'PLC Hardware & Wiring: Sink/Source Inputs, Relay/Transistor Outputs, Power Supply, Analog/Digital I/O Modules',
                'Ladder Logic Programming (IEC 61131-3): NO/NC Contacts, Timers (TON, TOF, TP), Counters (CTU, CTD), Math & Compare',
                'Advanced PLC Instructions: Sequencers, Shift Registers, Analog Scaling (4-20mA / 0-10V), PID Temperature Loops',
                'SCADA & HMI Development: Wonderware InTouch / WinCC Tag Creation, Real-Time Dynamic Graphics, Alarms & Trends',
                'VFD & Motor Drives: Variable Frequency Drive Parameter Tuning, Modbus RS-485 Communication with PLC'
            ],
            'tools': ['Siemens TIA Portal', 'Allen Bradley RSLogix 500', 'Wonderware InTouch SCADA', 'Delta PLC', 'Siemens V20 VFD'],
            'projects': [
                'Automated 4-Way Traffic Light Junction System with Emergency Override Logic on PLC',
                'Industrial Water Treatment & Pumping Station with SCADA Real-Time Level Monitoring & Alarm Trends',
                'Variable Frequency Drive (VFD) Closed-Loop Speed Control for Industrial Conveyor System'
            ],
            'career_roles': ['PLC Automation Engineer', 'SCADA Developer', 'Industrial Controls Specialist', 'Instrumentation Engineer'],
            'duration_info': '45 Days (Summer/Winter) / 6 Months (Full Industrial Apprenticeship)'
        },
        {
            'id': 'embedded-iot',
            'slug': 'embedded-iot',
            'title': 'Embedded Systems & Internet of Things (IoT)',
            'hindi_title': 'एम्बेडेड सिस्टम्स एवं इंटरनेट ऑफ थिंग्स (IoT)',
            'icon': 'fas fa-network-wired',
            'category': 'Smart Electronics & IoT',
            'highlight': 'Smart City & Tech Boom',
            'short_desc': 'Embedded C programming, microcontroller architectures (8051, AVR, ARM Cortex-M, ESP32/NodeMCU), sensor interfacing, wireless protocols (Wi-Fi, Bluetooth, Zigbee), and cloud IoT dashboards.',
            'modules': [
                'Microcontroller Fundamentals: Internal Architecture, Registers, Timers/Counters, Interrupts & GPIO Pin Mapping',
                'Embedded C Programming: Bitwise Operators, Memory Pointers, Structs, Hardware Abstraction Layers (HAL)',
                'Peripheral Communication Protocols: UART Serial, I2C Bus, SPI Protocol, ADC Conversion & PWM Signal Control',
                'Sensors & Actuators Interfacing: DHT11, Ultrasonic, PIR, Gas/Smoke Sensors, Relay Modules, LCD/OLED Displays',
                'IoT Networking & Cloud Integration: ESP32 Wi-Fi, HTTP REST Client, MQTT Publish/Subscribe Architecture',
                'IoT Cloud Platforms: Blynk IoT 2.0, ThingSpeak, Adafruit IO Dashboards, Real-Time Data Streaming & Smartphone Alerts'
            ],
            'tools': ['ESP32 / NodeMCU', 'Arduino IDE', 'Proteus Virtual Lab', 'Blynk IoT', 'ThingSpeak', 'Keil uVision'],
            'projects': [
                'Smart Agricultural Irrigation & Soil Health Monitoring IoT System with Mobile App Controls',
                'Industrial Smart Energy Meter with Remote Wi-Fi Data Logging & Tamper Detection Alerts',
                'Home Automation & Fire Safety Node with Gas Leakage Sensor, Auto Sprinkler Relay & Cloud SMS'
            ],
            'career_roles': ['Embedded Systems Engineer', 'IoT Solutions Architect Trainee', 'Firmware Developer'],
            'duration_info': '45 Days / 6 Months with Practical Hardware Kits'
        },
        {
            'id': 'circuit-pcb-design',
            'slug': 'circuit-pcb-design',
            'title': 'Circuit & Multilayer PCB Design Engineering',
            'hindi_title': 'सर्किट एवं मल्टीलेयर पीसीबी डिजाइन (KiCad / Proteus)',
            'icon': 'fas fa-circle-nodes',
            'category': 'Electronics Hardware Design',
            'highlight': 'Make in India Electronics Push',
            'short_desc': 'Schematic capture, electronic circuit simulation, component footprint creation, double-sided & multilayer PCB track routing, Design Rule Check (DRC), and Gerber file generation for manufacturing.',
            'modules': [
                'Electronic Components Theory: Passive/Active Components, Voltage Regulators, Transistors, Op-Amps & Protection Diodes',
                'Circuit Schematic Capture: Power Supply Design (5V/3.3V Linear & Buck Regulators), Noise Decoupling Capacitors',
                'Circuit Simulation with Proteus / Multisim: Transient Analysis, Frequency Response & AC/DC Parameter Checks',
                'PCB Layout & Component Footprints: Through-Hole (THT) vs Surface Mount Devices (SMD 0805, SOIC, QFP)',
                'Track Routing & Signal Integrity: Ground Planes, Copper Pours, Trace Width Calculations for Current, Via Placement',
                'Manufacturing Output: Design Rule Check (DRC), Bill of Materials (BOM) Export, Gerber Files & Drill Files Creation'
            ],
            'tools': ['KiCad EDA', 'Proteus Design Suite', 'EasyEDA', 'Altium Basics', 'Gerber Viewer'],
            'projects': [
                'Regulated Dual Power Supply (+12V, -12V, +5V) Double-Sided PCB Design & Gerber Generation',
                'Microcontroller-Based Smart Digital Thermostat Circuit Board with SMD Components',
                'Automotive 12V Battery Charger Protection Board with Overvoltage & Reverse Polarity Cutoff'
            ],
            'career_roles': ['PCB Layout Engineer', 'Hardware Design Trainee', 'Electronics Prototyping Specialist'],
            'duration_info': '45 Days / 6 Months Electronics Lab Training'
        },
        {
            'id': 'matlab-simulink',
            'slug': 'matlab-simulink',
            'title': 'MATLAB & Simulink Power Systems Simulation',
            'hindi_title': 'मैटलैब एवं सिमुलिंक पावर सिस्टम्स सिमुलेशन',
            'icon': 'fas fa-wave-square',
            'category': 'Mathematical Modeling & Power Systems',
            'highlight': 'Research & High-End Design',
            'short_desc': 'Numerical computing in MATLAB, block diagram simulation in Simulink, power electronics converter modeling, AC/DC motor speed control, and renewable grid integration studies.',
            'modules': [
                'MATLAB Programming: Matrices, Vectorization, Scripts, Functions, 2D/3D Plotting & Data Curve Fitting',
                'Simulink Environment: Block Libraries, Continuous/Discrete Solvers, Subsystems, Signal Routing & Scopes',
                'Power Electronics Modeling: Diode Rectifiers, Thyristor Firing, Buck-Boost DC-DC Converters, PWM Inverters',
                'Electric Machines & Drives: DC Shunt Motor Speed Control, 3-Phase Induction Motor V/f Scalar Drive Simulation',
                'Control Systems Analysis: Transfer Functions, Bode Plots, Root Locus, Nyquist Criterion & PID Controller Tuning',
                'Renewable Power Systems: Photovoltaic Array MPPT Algorithm Simulation & Wind Turbine Generator Interconnection'
            ],
            'tools': ['MATLAB R2024', 'Simulink', 'Simscape Electrical', 'Control System Toolbox'],
            'projects': [
                'Maximum Power Point Tracking (MPPT - Perturb & Observe) Solar Converter Simulation in Simulink',
                'Speed Control of 3-Phase Induction Motor using Closed-Loop V/f Inverter Drive with PID Tuning',
                'Active Power Factor Correction (PFC) Boost Converter Simulation with Total Harmonic Distortion (THD) Analysis'
            ],
            'career_roles': ['Power Systems Engineer', 'MATLAB Simulation Specialist', 'Control Systems Engineer Trainee'],
            'duration_info': '45 Days Fast-Track / 6 Months Research Batch'
        },
        {
            'id': 'solar-pv-systems',
            'slug': 'solar-pv-systems',
            'title': 'Solar PV System Design & Rooftop Engineering',
            'hindi_title': 'सोलर पीवी सिस्टम डिजाइन एवं रूफटॉप सोलर इंजीनियरिंग',
            'icon': 'fas fa-solar-panel',
            'category': 'Renewable Energy & Solar',
            'highlight': 'Green Energy Revolution',
            'short_desc': 'Solar radiation calculation, shadow analysis, on-grid & off-grid solar system sizing, string inverter selection, battery energy storage systems, and PVSyst computer simulation.',
            'modules': [
                'Solar Photovoltaic Science: Solar Irradiance, Tilt Angle, Azimuth, Temperature Coefficients, PV Cell Characteristics',
                'Solar Panels & Modules: Monocrystalline vs Polycrystalline, Bifacial Panels, TopCon Technology & Degradation Rates',
                'Balance of System (BOS): On-Grid Inverters, Hybrid Inverters, Charge Controllers (PWM/MPPT), Surge Protection Devices (SPD)',
                'System Sizing Calculations: Daily Load Estimation, PV Array Sizing, Battery Bank Sizing for Off-Grid Backup',
                'Computer-Aided Simulation with PVSyst: 3D Shading Scene, Performance Ratio (PR), Energy Yield & Loss Diagrams',
                'Government Policies & Net-Metering: MNRE Subsidies, DISCOM Net-Metering Applications, Single Line Diagram (SLD)'
            ],
            'tools': ['PVSyst Software', 'AutoCAD Electrical (SLD)', 'SolarGIS', 'HelioScope Basics'],
            'projects': [
                'Complete 50 kWp Commercial Rooftop On-Grid Solar PV Plant Design & PVSyst Generation Report',
                '10 kVA Hybrid Solar System with Lithium Battery Storage Sizing for Residential Hospital Backup',
                'Engineering Single Line Diagram (SLD) & DC/AC Cable Sizing Calculation for 1 MW Solar Farm'
            ],
            'career_roles': ['Solar Design Engineer', 'Rooftop Solar Project Engineer', 'Renewable Energy Consultant'],
            'duration_info': '45 Days / 6 Months Renewable Energy Project'
        },
        {
            'id': 'ev-technology-bms',
            'slug': 'ev-technology-bms',
            'title': 'Electric Vehicle (EV) Technology & BMS Systems',
            'hindi_title': 'इलेक्ट्रिक व्हीकल (EV) टेक्नोलॉजी एवं बैटरी मैनेजमेंट सिस्टम (BMS)',
            'icon': 'fas fa-charging-station',
            'category': 'Electric Mobility & Green Automotive',
            'highlight': 'Future Mobility Sector',
            'short_desc': 'Electric powertrain architecture, BLDC & PMSM traction motor controllers, Lithium-Ion battery chemistry, Battery Management System (BMS) balancing algorithms, and EV charging infrastructure.',
            'modules': [
                'EV Powertrain Fundamentals: HEV, PHEV, BEV Architectures, Vehicle Dynamics, Tractive Effort & Range Estimation',
                'Electric Traction Motors: BLDC Motors, Permanent Magnet Synchronous Motors (PMSM), Field Oriented Control (FOC)',
                'Motor Controller Electronics: Inverter Power Stages (IGBT/MOSFET H-Bridge), Regenerative Braking Operation',
                'Lithium-Ion Battery Technology: Cylindrical/Prismatic Cells (NMC, LFP Chemistries), C-Rate, State of Charge (SoC)',
                'Battery Management System (BMS): Cell Voltage Monitoring, Passive/Active Cell Balancing, Thermal Protection, CAN Bus',
                'EV Charging Standards: AC Slow Charging (Type 2), DC Fast Charging (CCS2, CHAdeMO), On-Board Chargers (OBC)'
            ],
            'tools': ['MATLAB EV Powertrain Blockset', 'Simulink BMS Models', 'CANalyzer Basics', 'SolidWorks Battery CAD'],
            'projects': [
                'Electric 2-Wheeler Powertrain Simulation with Speed-Torque Profile & Battery Range Prediction',
                '48V 13S Lithium-Ion Battery Pack Design with Passive Cell Balancing & Thermal Safety Model',
                'Simulation of Regenerative Braking Energy Recovery Efficiency in Urban Driving Cycle'
            ],
            'career_roles': ['EV Powertrain Engineer', 'BMS Testing Engineer Trainee', 'Electric Mobility Specialist'],
            'duration_info': '45 Days / 6 Months Comprehensive Training'
        }
    ],

    'ce': [
        {
            'id': 'autocad-civil-drafting',
            'slug': 'autocad-civil-drafting',
            'title': 'AutoCAD Civil 2D/3D & Municipal Approval Plans',
            'hindi_title': 'ऑटोकैड सिविल ड्राफ्टिंग एवं विकास प्राधिकरण नक्शा पासिंग',
            'icon': 'fas fa-compass-drafting',
            'category': 'Civil Drafting & Municipal Plans',
            'highlight': 'Essential for Every Civil Engineer',
            'short_desc': 'Architectural floor plans, elevation views, structural cross-sections, staircase detailing, Vastu compliance, and municipal development authority (LDA/Awas Vikas) submission bylaws.',
            'modules': [
                'Civil Drafting Fundamentals: Architectural Scales (Metric & Imperial), Coordinate Systems, Drawing Limits & Units',
                'Residential Building Floor Plans: Room Layouts, Doors/Windows Schedule, Wall Thicknesses, Column Orientations',
                'Elevations & Cross-Sections: Front/Side Exterior Elevations, Section through Staircase & Toilet, Foundation Details',
                'Vastu Shastra Principles: Ideal Directional Placement for Kitchen, Master Bedroom, Pooja Room & Entrance',
                'Municipal Sanction Drawing Standards: Setback Lines, Floor Area Ratio (FAR), Ground Coverage, Rainwater Harvesting',
                'Structural Working Blueprints: Plinth Beam Layout, Footing Reinforcement Schedules, Septic Tank & Slab Detailing'
            ],
            'tools': ['AutoCAD Civil 2D/3D', 'Autodesk DWG TrueView', 'Building Bylaw Codes (NBC 2016)', 'Print Layout Viewports'],
            'projects': [
                'Complete G+2 Residential Duplex House Plan with Vastu Layout, Sectional Elevation & Authority Approval Sheet',
                'Commercial Multi-Storey Complex Submission Blueprint with Parking Area & Fire Escape Standards',
                'Detailed RCC Structural Working Drawings of Plinth Beam, Columns & Staircase Reinforcement'
            ],
            'career_roles': ['Civil CAD Draftsman', 'Site Engineer Trainee', 'Architectural Planning Consultant'],
            'duration_info': '45 Days / 6 Months with Practical Blueprint Sessions'
        },
        {
            'id': 'revit-architecture-bim',
            'slug': 'revit-architecture-bim',
            'title': 'Revit Architecture & BIM (Building Information Modeling)',
            'hindi_title': 'रेविट आर्किटेक्चर एवं बीआईएम (3D मॉडलिंग व वॉकथ्रू)',
            'icon': 'fas fa-hotel',
            'category': 'BIM & 3D Architectural Modeling',
            'highlight': 'Modern Construction Standard',
            'short_desc': 'Full parametric Building Information Modeling (BIM) using Autodesk Revit: 3D architectural elements, curtain walls, parametric families, material schedules, clash detection, and photorealistic rendering.',
            'modules': [
                'BIM Fundamentals & Revit Interface: Levels, Grids, 3D Building Elements, Project Browser & Properties Palette',
                'Architectural Modeling: Compound Walls, Custom Doors/Windows, Floors, Ceilings, Complex Roofs & Fascia/Gutters',
                'Curtain Walls & Storefronts: Curtain Grids, Mullions, Glass Panels, Spider Fittings & Structural Glazing',
                'Circulation & Interiors: Custom Stairs (Monolithic/Assembled), Railings, Ramps, Cabinetry & Interior Layouts',
                'Schedules & Material Takeoffs: Automated Door/Window Schedules, Room Area Tags, Concrete & Brick Quantity Takeoffs',
                'Rendering & Animation: Day/Night Sun Studies, Photorealistic Camera Views, Exterior Walkthroughs & Lumion Basics'
            ],
            'tools': ['Autodesk Revit 2024', 'Enscape 3D', 'Lumion', 'Autodesk Navisworks Basics'],
            'projects': [
                'Modern 3D Luxury Villa BIM Project with Parametric Families, Interior Lighting & Material Takeoff',
                'Institutional College Campus Building 3D Architectural Model with Schedules & Walkthrough Video',
                'Commercial High-Rise Facade Modeling with Curtain Glazing & Automated Quantity Estimations'
            ],
            'career_roles': ['BIM Modeler / Specialist', 'Revit Architectural Designer', 'Visualizer & 3D Artist'],
            'duration_info': '45 Days (Summer/Winter) / 6 Months (BIM Internship)'
        },
        {
            'id': 'staad-pro-structural',
            'slug': 'staad-pro-structural',
            'title': 'STAAD Pro Structural Analysis & RCC Design',
            'hindi_title': 'स्टैड प्रो स्ट्रक्चरल एनालिसिस एवं आरसीसी स्ट्रक्चर डिजाइन',
            'icon': 'fas fa-archway',
            'category': 'Structural Engineering & Analysis',
            'highlight': 'Highest Paid Civil Core Domain',
            'short_desc': 'Multi-storey building frame modeling, dead/live load application (IS 875 Part 1 & 2), wind load analysis (IS 875 Part 3), seismic earthquake load calculation (IS 1893:2016), and RCC beam/column design (IS 456:2000).',
            'modules': [
                'Structural Engineering Concepts: Bending Moment Diagrams (BMD), Shear Force Diagrams (SFD), Deflection & Boundary Supports',
                'Geometry Modeling in STAAD Pro: Snap Node/Beam, Coordinate Generation, Translational Repeat, Circular Grids',
                'Member Properties & Material Assignment: Concrete Grade (M25, M30), Steel Grade (Fe500), Beam/Column Section Dimensions',
                'Load Calculations & Combinations: Dead Load (Self-Weight, Wall, Slab), Live Load, Wind Load & Load Combination Factors',
                'Seismic Analysis (IS 1893:2016): Seismic Zone IV/V Factors, Response Reduction (R), Importance Factor (I), Response Spectrum Method',
                'Concrete Design Output: RCC Beam Longitudinal & Shear Rebar Detailing, Column P-M Interaction Curves & Foundation Sizing'
            ],
            'tools': ['Bentley STAAD.Pro CONNECT Edition', 'STAAD Foundation Advanced', 'IS 456:2000', 'IS 1893:2016'],
            'projects': [
                'G+5 Commercial Office Complex Complete Structural Analysis under Wind & Earthquake Loads in STAAD.Pro',
                'Multi-Bay Industrial Steel Truss Shed Design with Wind Uplift Forces & Purlin Sizing',
                'Isolated & Combined Footing Structural Design with Soil Bearing Capacity Verification in STAAD Foundation'
            ],
            'career_roles': ['Structural Design Engineer Trainee', 'RCC Consultant', 'Civil Analysis Specialist'],
            'duration_info': '45 Days / 6 Months Comprehensive Structural Design'
        },
        {
            'id': '3ds-max-vray-civil',
            'slug': '3ds-max-vray-civil',
            'title': '3ds Max & V-Ray Architectural Visualization',
            'hindi_title': '3ds मैक्स एवं वी-रे आर्किटेक्चरल 3D विज़ुअलाइज़ेशन',
            'icon': 'fas fa-cubes-stacked',
            'category': '3D Visualization & Exterior Facade',
            'highlight': 'Creative Civil Architecture',
            'short_desc': 'Transform 2D AutoCAD plans into hyper-realistic 3D exterior building renders, landscape elevation views, V-Ray camera exposure, sun lighting simulation, and ultra-high-definition texture maps.',
            'modules': [
                'Importing AutoCAD Plans into 3ds Max: Spline Editing, Extrude, Bevel, Lathe & Editable Poly Modeling',
                'Exterior Architectural Detailing: Balcony Railings, Pergolas, Roof Parapets, Modern Facade Fins & Window Frames',
                'V-Ray Material Creation: Realistic Concrete, Glass Reflections, Natural Wood, Metals, Tiles & Grass Displacement',
                'V-Ray Lighting Systems: V-Ray Sun, V-Ray Sky, HDRI Environment Maps, Artificial Spotlights & LED Strip Lights',
                'V-Ray Physical Camera: F-Number, Shutter Speed, ISO Sensitivity, Depth of Field & Perspective Correction',
                'Post-Production in Photoshop: Ambient Occlusion, Color Grading, Sky Replacement & High-Resolution Render Output'
            ],
            'tools': ['Autodesk 3ds Max 2024', 'Chaos V-Ray', 'Adobe Photoshop', 'Forest Pack Plugin'],
            'projects': [
                'Photorealistic Day & Night Exterior 3D Visualizer of a Modern Triplex Luxury Residence with Landscape',
                'Commercial Shopping Mall Grand Entrance Facade Elevation with Glass Reflections & Accent LED Lighting',
                'High-Resolution Master Plan Architectural Aerial 3D Birds-Eye View with Roads & Surrounding Greenery'
            ],
            'career_roles': ['3D Visualizer', 'Architectural Exterior Renderer', 'Facade Designer'],
            'duration_info': '45 Days / 6 Months Hands-on Practical Lab'
        },
        {
            'id': 'total-station-surveying',
            'slug': 'total-station-surveying',
            'title': 'Total Station, GPS & Drone Land Surveying',
            'hindi_title': 'टोटल स्टेशन, जीपीएस एवं ड्रोन लैंड सर्वेइंग प्रैक्टिकल',
            'icon': 'fas fa-mountain',
            'category': 'Geodetic Surveying & Mapping',
            'highlight': 'Field Work Practical',
            'short_desc': 'Hands-on field surveying instruments: Electronic Total Station (ETS) setup, horizontal/vertical angles, EDM distance measurement, contour topography, GPS coordinate mapping, and drone survey processing.',
            'modules': [
                'Introduction to Advanced Surveying: Principle of Triangulation, Traverse, Benchmarks & Geodetic Datums',
                'Total Station Instrument Operations: Tripod Leveling, Centering with Optical/Laser Plummet, Electronic Tilt Sensors',
                'Field Measurements: Remote Elevation Measurement (REM), Missing Line Measurement (MLM), Resection & Stake-Out',
                'Topographical Survey & Contour Mapping: Data Collection of Points, Northing/Easting/RL, Transfer to AutoCAD Civil 3D',
                'Global Positioning System (GPS) / DGPS: Satellite Constellations, Real-Time Kinematic (RTK) Rover & Base Setup',
                'Drone Survey Fundamentals: Flight Mission Planning, Ground Control Points (GCPs), Orthomosaic Generation & DEM'
            ],
            'tools': ['Leica / Sokkia Total Station', 'AutoCAD Civil 3D', 'Trimble DGPS', 'SurvCE Field Software'],
            'projects': [
                'Campus Topographical Survey with Total Station: Generating Complete Contour Map in Civil 3D',
                'Road Alignment Survey & Longitudinal Profile (L-Section & Cross-Section) Calculation for Highway Project',
                'Boundary Demarcation & Stake-Out Grid Setting for a 10-Acre Housing Township Layout'
            ],
            'career_roles': ['Land Surveyor', 'Total Station Field Engineer', 'Geomatics Technician Trainee'],
            'duration_info': '45 Days On-Field Practical / 6 Months Apprenticeship'
        },
        {
            'id': 'quantity-estimation-costing',
            'slug': 'quantity-estimation-costing',
            'title': 'Quantity Estimation, BBS & Project Costing',
            'hindi_title': 'क्वांटिटी एस्टिमेशन, बार बेंडिंग शेड्यूल (BBS) एवं प्रोजेक्ट कॉस्टिंग',
            'icon': 'fas fa-calculator',
            'category': 'Quantity Surveying & Billing',
            'highlight': 'High Site Demand',
            'short_desc': 'Detailed measurement of earthwork, RCC concrete, brickwork, plastering, Bar Bending Schedule (BBS) cutting length calculations, Bill of Quantities (BOQ), rate analysis, and CPWD/PWD specifications.',
            'modules': [
                'Estimation Methods: Long Wall-Short Wall Method, Center Line Method, Deductions for Openings (IS 1200)',
                'Earthwork & Substructure: Trench Excavation, Sand Filling, PCC Bed, Trapezoidal/Step Footing Quantities',
                'Superstructure Concrete & Brickwork: Column Volume, Beam Concrete, Slab Calculation & Mortar Ratios (1:4, 1:6)',
                'Bar Bending Schedule (BBS): Hook Allowances, Bend Deductions (45°, 90°, 135°), Development Length (Ld), Column Ties & Stirrups',
                'Bill of Quantities (BOQ) & Tender Prep: Preparing Itemized BOQ Sheets, Standard CPWD Schedule of Rates (DSR)',
                'Rate Analysis & Contractor Billing: Material Cost, Labour Constants, Equipment Hire, Overheads & Contractor Profit'
            ],
            'tools': ['Microsoft Excel for Quantity Surveying', 'AutoCAD Plan Measuring', 'CPWD DSR Schedules'],
            'projects': [
                'Complete Detailed Quantity Estimate & Cost Estimation of a Double-Storey RCC Residential Building',
                'Comprehensive Bar Bending Schedule (BBS) for Footings, Columns, Plinth Beams & Two-Way Roof Slab',
                'Preparation of Contractor Running Account (RA) Bill & Rate Analysis for High-End Construction Tender'
            ],
            'career_roles': ['Quantity Surveyor (QS)', 'Billing & Estimation Engineer', 'Project Costing Analyst'],
            'duration_info': '45 Days / 6 Months Comprehensive Training'
        }
    ],

    'fdgt': [
        {
            'id': 'fashion-cad-illustration',
            'slug': 'fashion-cad-illustration',
            'title': 'Fashion CAD & Digital Apparel Illustration',
            'hindi_title': 'फैशन कैड एवं डिजिटल अपैरल इलस्ट्रेशन (Illustrator / Photoshop)',
            'icon': 'fas fa-palette',
            'category': 'Fashion Design CAD',
            'highlight': 'Creative Fashion Industry Favorite',
            'short_desc': 'Master vector digital fashion sketching on Adobe Illustrator, 9-head & 10-head fashion croquis, digital rendering of silk, denim, chiffon fabrics, mood boards, and apparel tech packs.',
            'modules': [
                'Digital Fashion Design Basics: 8-Head, 9-Head & 10-Head Proportionate Fashion Figure (Croquis) Drawing',
                'Adobe Illustrator for Fashion: Pen Tool Mastery, Vector Garment Flats, Seams, Stitches, Zippers & Buttons',
                'Fabric Texture & Pattern Rendering: Creating Digital Denim, Plaid, Houndstooth, Satin, Chiffon & Leather Textures',
                'Color Palettes & Forecasting: Pantone Color Systems, Seasonal Trends, Mood Boards & Concept Storyboards',
                'Apparel Tech Pack Development: Spec Sheets, Measurement Charts, Construction Details, Bill of Materials for Factory',
                'Portfolio Design: Creating a High-Fashion Capsule Collection Lookbook for Export Houses & Fashion Brands'
            ],
            'tools': ['Adobe Illustrator CC', 'Adobe Photoshop', 'CorelDRAW', 'Digital Drawing Tablets'],
            'projects': [
                'Complete 6-Ensemble Designer Capsule Collection with Technical Flats, Mood Board & Fabric Swatches',
                'Detailed Industrial Garment Tech Pack for an Export Ready Denim Jacket with Measurement Tolerance Table',
                'Digital Haute Couture Evening Gown Illustration with Shading, Drape Realism & Accessory Styling'
            ],
            'career_roles': ['Fashion CAD Designer', 'Digital Apparel Illustrator', 'Assistant Fashion Designer Trainee'],
            'duration_info': '45 Days / 6 Months Studio Lab Training'
        },
        {
            'id': 'pattern-making-grading',
            'slug': 'pattern-making-grading',
            'title': 'Pattern Making, Draping & Industrial Grading',
            'hindi_title': 'पैटर्न मेकिंग, ड्रेपिंग एवं इंडस्ट्रियल साइज ग्रेडिंग',
            'icon': 'fas fa-scissors',
            'category': 'Pattern Engineering & Draping',
            'highlight': 'Core Garment Industry Skill',
            'short_desc': 'Drafting basic slopers (bodice, skirt, sleeve, trouser), dart manipulation techniques, 3D muslin draping on dress forms, and multi-size pattern grading for standard export markets (XS to XXL).',
            'modules': [
                'Body Measurements & Sizing Systems: Anthropometric Measurements, Standard International Size Charts (US/UK/EU)',
                'Basic Sloper Drafting: Standard Front/Back Bodice Sloper, Sleeve Block, Basic Skirt & Trouser Foundation',
                'Dart Manipulation Techniques: Pivot Method, Slash-and-Spread Method, French Darts, Princess Seams, Empire Lines',
                'Collars, Necklines & Sleeves: Peter Pan Collar, Mandarin Collar, Shirt Collar, Raglan, Kimono & Puff Sleeves',
                '3D Draping on Dress Forms: Muslin Preparation, Grain Lines, Draping Cowl Necklines, Flounces, Gathers & Bustiers',
                'Industrial Pattern Grading: Manual & CAD Sizing Transformation from Size Small to Medium, Large, XL, XXL'
            ],
            'tools': ['Pattern Drafting Tools', 'L-Scale / French Curves', 'Professional Dress Forms', 'Gerber / Optitex Basics'],
            'projects': [
                'Pattern Drafting & Toile Stitching of a Structured Western Blazer with Flap Pockets & Notched Lapels',
                'Creative Draping of an Asymmetric Evening Cocktail Dress on Dress Form with Cowl Neckline',
                'Industrial Master Pattern Set with Multi-Size Grading Nest for Women’s Formal Shirt'
            ],
            'career_roles': ['Master Pattern Maker', 'Technical Garment Drafter', 'Grading Specialist', 'Sample Room Coordinator'],
            'duration_info': '45 Days / 6 Months Practical Studio Sessions'
        },
        {
            'id': 'garment-manufacturing-sewing',
            'slug': 'garment-manufacturing-sewing',
            'title': 'Garment Construction & Industrial Sewing Tech',
            'hindi_title': 'गारमेंट मैन्युफैक्चरिंग एवं इंडस्ट्रियल सिलाई टेक्नोलॉजी',
            'icon': 'fas fa-tape',
            'category': 'Apparel Production & Sewing',
            'highlight': 'Factory Floor Operations',
            'short_desc': 'Industrial single needle lockstitch (SNLS), overlock (serger), flatlock machines, seam types (plain, French, flat-felled), zipper attachment, placket construction, and garment assembly lines.',
            'modules': [
                'Industrial Sewing Machine Operation: Threading, Tension Adjustment, Needle Numbering, Preventive Maintenance',
                'Seams & Stitch Classification: ASTM D6193 Seam Types (Class 100 to Class 600), Plain, French, Hong Kong Seam Finishes',
                'Garment Components Assembly: Continuous & Tailored Plackets, Cuffs, Collars, Patch Pockets, Inseam Pockets',
                'Fasteners & Closures: Concealed Zippers, Fly Front Zippers, Hook-and-Eye, Buttonholes, Snap Fasteners',
                'Garment Assembly Flow: Line Balancing, Progressive Bundle System (PBS), Unit Production System (UPS)',
                'Garment Quality Inspection: Seam Puckering Mitigation, Shade Variation Checks, AQL 2.5 Quality Standards'
            ],
            'tools': ['Juki Single Needle Lockstitch', 'Overlock Machine (4-Thread)', 'Steam Ironing Tables', 'Quality AQL Charts'],
            'projects': [
                'End-to-End Construction of a Men’s Tailored Formal Shirt with Fused Collar, Cuffs & Double Yoke',
                'Stitching of Women’s Tailored Trouser with Fly Zip, Slant Pockets & Waistband Interfacing',
                'Production Quality Control Audit & Defect Analysis Report for a Batch of 50 Finished Garments'
            ],
            'career_roles': ['Garment Production Technologist', 'Sample Room Tailor / Master', 'Apparel Quality Inspector'],
            'duration_info': '45 Days / 6 Months Apparel Workshop Training'
        },
        {
            'id': 'fashion-merchandising-production',
            'slug': 'fashion-merchandising-production',
            'title': 'Fashion Merchandising & Apparel Production',
            'hindi_title': 'फैशन मर्चेंडाइजिंग एवं अपैरल प्रोडक्शन मैनेजमेंट',
            'icon': 'fas fa-boxes-packing',
            'category': 'Fashion Business & Supply Chain',
            'highlight': 'Executive Corporate Roles',
            'short_desc': 'Buying house operations, garment cost sheet calculation, fabric consumption calculation, Time & Action (T&A) calendar management, export documentation, and apparel supply chain.',
            'modules': [
                'Role of an Apparel Merchandiser: Sampling, Product Development, Communication with International Buyers & Brands',
                'Fabric & Trims Sourcing: Sourcing Woven/Knitted Fabrics, GSM Verification, Lab Dips, Strike-Offs & Trim Approval',
                'Costing & Consumption Calculation: Fabric Consumption Formula for Woven/Knits, CMT (Cut-Make-Trim) Costing Sheet',
                'Time and Action (T&A) Calendar: Lead Time Planning, Production Tracking Milestones, Bottleneck Management',
                'Apparel Quality Systems: Pre-Production Meeting, During Production Inspection (DUPRO), Final Random Inspection (FRI)',
                'Export Documentation & Compliance: Letter of Credit (LC), Bill of Lading, Social Compliance (SEDEX, WRAP, BSCI)'
            ],
            'tools': ['Microsoft Excel Merchandising Templates', 'ERP for Garment Exports', 'T&A Trackers', 'Costing Sheets'],
            'projects': [
                'Comprehensive Cost Sheet & Fabric Consumption Estimation for 10,000 Pcs Export Polo T-Shirt Order',
                'End-to-End Time & Action (T&A) Calendar Preparation for a Spring/Summer Women’s Wear Buyer Account',
                'Pre-Production Pack & Quality Approval Dossier for International Brand Compliance'
            ],
            'career_roles': ['Fashion Merchandiser', 'Assistant Merchandiser', 'Sourcing Specialist', 'Production Planner'],
            'duration_info': '45 Days / 6 Months Industry Apprenticeship'
        },
        {
            'id': 'textile-surface-ornamentation',
            'slug': 'textile-surface-ornamentation',
            'title': 'Textile & Fabric Surface Ornamentation',
            'hindi_title': 'टेक्सटाइल सरफेस ऑर्नामेंटेशन (कढ़ाई, टाई-डाई व प्रिंटिंग)',
            'icon': 'fas fa-wand-magic-sparkles',
            'category': 'Surface Embellishment & Crafts',
            'highlight': 'Indian Heritage & Modern Couture',
            'short_desc': 'Traditional and contemporary embroidery (Zardozi, Chikankari stitches, Kantha), tie-and-dye (Bandhani, Shibori), block printing, fabric stenciling, beadwork, and modern couture embellishment.',
            'modules': [
                'Historical Overview of Indian Craft Heritage: Chikankari of Lucknow, Zardozi, Kantha, Phulkari & Kasuti Traditions',
                'Hand Embroidery Stitches: Stem, Satin, French Knots, Chain, Herringbone, Bullion Knots & Couching Techniques',
                'Traditional Resist Dyeing: Bandhani Techniques, Clamp Dyeing, Japanese Shibori Folding & Ombre Dip Dyeing',
                'Block Printing & Stenciling: Wooden Block Printing Alignment, Pigment Paste Preparation & Repeat Registrations',
                'Couture Embellishment: Hand Beadwork, Sequin Application, Ribbon Work, Threadwork & 3D Fabric Manipulation',
                'Product Application & Market Creation: Applying Craft Techniques on Haute Couture Garments, Stoles & Home Furnishings'
            ],
            'tools': ['Adda Wooden Frames', 'Ari Needles', 'Carved Wooden Blocks', 'Dyeing Baths', 'Beadwork Materials'],
            'projects': [
                'Handcrafted Chikankari & Zardozi Embellished Yoke Panel for a Luxury Wedding Kurta',
                'Contemporary Indigo Shibori Resist-Dyed Silk Stole Collection with Geometrical Foldings',
                'Traditional Wooden Hand Block Printed Cotton Saree / Fabric Yardage with Pigment Dye Finishes'
            ],
            'career_roles': ['Surface Ornamentation Specialist', 'Embroidery & Craft Designer', 'Couture Embellishment Artist'],
            'duration_info': '45 Days / 6 Months Practical Studio Sessions'
        }
    ],

    'td': [
        {
            'id': 'textile-cad-nedgraphics',
            'slug': 'textile-cad-nedgraphics',
            'title': 'Textile CAD (NedGraphics / Tex-Design / ArahWeave)',
            'hindi_title': 'टेक्सटाइल कैड डिजाइनिंग (NedGraphics / Tex-Design)',
            'icon': 'fas fa-vr-cardboard',
            'category': 'Textile Digital CAD',
            'highlight': 'Modern Weaving Industry Standard',
            'short_desc': 'Digital dobby and jacquard textile CAD simulation, yarn library creation, colorway variations, digital fabric textures, weave library integration, and realistic 3D garment drape mapping.',
            'modules': [
                'Textile CAD Software Architecture: NedGraphics / Tex-Design Suite Modules, Raster to Vector Weave Conversion',
                'Color Palettes & Color Reduction: Cleaning Scanned Artwork, RGB/CMYK to Index Colors, Pantone Textile Colors',
                'Dobby Weave Generation: Designing Twills, Satins, Honeycomb, Diamond Weaves, Peg Plan & Draft Generation',
                'Jacquard CAD Designing: Large Repeat Motifs, Weave Structure Assignment, Float Checking, Density Setting',
                'Yarn Simulation & Textures: Melange Yarns, Slub Yarns, Space-Dyed Yarns, Filament Simulation & Fabric Thickness',
                '3D Texture Drape & Presentation: Draping Designed Fabrics onto Photorealistic Living Rooms, Curtains & Apparel Models'
            ],
            'tools': ['NedGraphics Textile CAD', 'Tex-Design', 'ArahWeave Basics', 'Photoshop for Textiles'],
            'projects': [
                'Creation of a Complete Jacquard Upholstery Fabric Design with Multi-Color Weave Assignment & 3D Drape',
                'Seasonal Yarn-Dyed Dobby Shirting Check & Stripe Collection with 8 Diverse Colorway Combinations',
                'Digital Saree / Scarf Border & Pallu Design with Traditional Paisley Motifs & Repeat Verification'
            ],
            'career_roles': ['Textile CAD Designer', 'Jacquard / Dobby CAD Artist', 'Fabric Development Trainee'],
            'duration_info': '45 Days / 6 Months Hands-on Computer Lab'
        },
        {
            'id': 'jacquard-dobby-weaving',
            'slug': 'jacquard-dobby-weaving',
            'title': 'Jacquard & Dobby Weaving Technology',
            'hindi_title': 'जैकवार्ड एवं डॉबी वीविंग टेक्नोलॉजी एवं लूम ऑपरेशन्स',
            'icon': 'fas fa-arrows-split-up-and-left',
            'category': 'Weaving Technology & Looms',
            'highlight': 'Core Textile Manufacturing',
            'short_desc': 'Yarn warping, sizing, drafting, lifting plans, shuttleless rapier and air-jet looms, electronic jacquard harness setups, fabric defect prevention, and fabric structural calculations.',
            'modules': [
                'Weaving Preparation: Yarn Winding, Sectional Warping, Sizing Calculations, Drawing-In & Reeding Practices',
                'Basic Fabric Structures: Plain Weave & Derivatives (Rib, Basket), Twill Weave Angles, Satin/Sateen Structures',
                'Complex Weaves: Extra Warp & Extra Weft Figuring, Terry Towel Weave, Double Cloth, Backed Fabrics & Damask',
                'Loom Mechanisms: Primary Motions (Shedding, Picking, Beat-Up), Secondary (Let-Off, Take-Up), Auxiliary Stop Motions',
                'Modern Shuttleless Weaving: Rapier Looms, Air-Jet Looms, Projectile Looms & Electronic Jacquard Controller Setup',
                'Fabric Calculations: Ends Per Inch (EPI), Picks Per Inch (PPI), Warp/Weft Crimp %, Fabric GSM & Yarn Requirement'
            ],
            'tools': ['Sample Weaving Looms', 'Draft & Lifting Grid Software', 'Counting Glass', 'GSM Balances'],
            'projects': [
                'Drafting, Lifting Plan & Physical Handloom Weaving of a Cotton Twill Checked Sample Fabric',
                'Structural Design & Technical Specification Sheet of an Extra-Weft Brocade Jacquard Fabric',
                'Comprehensive EPI/PPI & Yarn Count Analysis Report for Heavyweight Upholstery Fabric Sample'
            ],
            'career_roles': ['Weaving Master Trainee', 'Textile Production Technologist', 'Loom Operations Supervisor'],
            'duration_info': '45 Days / 6 Months Industrial Loom Training'
        },
        {
            'id': 'traditional-digital-printing',
            'slug': 'traditional-digital-printing',
            'title': 'Traditional & Digital Textile Printing Technology',
            'hindi_title': 'पारंपरिक एवं डिजिटल फैब्रिक प्रिंटिंग टेक्नोलॉजी',
            'icon': 'fas fa-stamp',
            'category': 'Textile Printing & Sublimation',
            'highlight': 'Booming Digital Fabric Market',
            'short_desc': 'Screen preparation, rotary screen printing, flatbed printing, direct-to-fabric digital printing, sublimation heat transfer, pigment & reactive print paste formulation, and steaming/curing.',
            'modules': [
                'Color Chemistry & Printing Pastes: Thickeners (Sodium Alginate, Synthetic), Pigments, Binders, Reactive Dyes, Disperse Dyes',
                'Screen Making Technology: Degreasing, Photo-Emulsion Coating, Exposure, Wash-Out & Screen Mesh Count (T-Rating)',
                'Traditional Screen Printing: Flatbed Table Printing, Squeegee Angles & Pressure, Multi-Color Registration Precision',
                'Rotary Screen Printing: Nickel Perforated Cylinders, Continuous Fabric Feed, High-Volume Factory Production',
                'Digital Textile Printing (DTP): Direct-to-Garment (DTG), Direct-to-Fabric (DTF), Roll-to-Roll Sublimation Heat Transfer',
                'Post-Printing Processes: Steaming for Dye Fixation, Washing Off Unfixed Dye, Stenter Curing & Softening Finishes'
            ],
            'tools': ['Digital Sublimation Heat Press', 'Screen Exposure Units', 'Textile Printing Tables', 'Color Kitchen Lab'],
            'projects': [
                'Development of a 4-Color Repeat Floral Screen Printed Cotton Table Linen Collection on Flatbed Table',
                'Digital Sublimation Printing of High-Definition Geometric Prints on Polyester Sportswear Apparel',
                'Print Paste Rheology & Colorfastness to Washing Evaluation Report for Reactive Printed Fabrics'
            ],
            'career_roles': ['Textile Printing Specialist', 'Digital Sublimation Print Manager', 'Color Kitchen Supervisor'],
            'duration_info': '45 Days / 6 Months Practical Print Workshop'
        },
        {
            'id': 'yarn-manufacturing-fiber-science',
            'slug': 'yarn-manufacturing-fiber-science',
            'title': 'Yarn Manufacturing & Fiber Science',
            'hindi_title': 'यार्न मैन्युफैक्चरिंग एवं फाइबर साइंस (कताई व टेस्टिंग)',
            'icon': 'fas fa-fingerprint',
            'category': 'Spinning & Fiber Science',
            'highlight': 'Foundation of All Textiles',
            'short_desc': 'Classification of natural & synthetic fibers, blowroom operations, carding, drawing, roving, ring spinning frames, rotor open-end spinning, yarn count numbering (Ne, Tex, Denier), and tensile testing.',
            'modules': [
                'Textile Fiber Science: Cotton, Wool, Silk, Jute, Viscose Rayon, Polyester, Nylon, Spandex & Microfibers',
                'Fiber Identification: Microscopic Examination, Burning Test, Chemical Solubility & Moisture Regain %',
                'Spinning Preparation: Blowroom Bale Plucking, Cleaning Efficiency, Carding Machine Sliver Formation',
                'Draw Frame & Combing: Doubling & Drafting Principles, Parallelization, Roving Frame Twist Insertion',
                'Ring Spinning Frame: Spindle Drives, Traveler Selection, Ballooning Control, Yarn Twisting & Winding',
                'Yarn Testing & Quality: Yarn Count Measurement (Wrap Reel & Balance), Single Yarn Tensile Strength, CSP & Imperfections'
            ],
            'tools': ['Wrap Reel', 'Yarn Twist Tester', 'Fiber Microscope', 'Lea Strength Tester', 'Trash Analyzer'],
            'projects': [
                'Comparative Tensile Strength & CSP Analysis of 30s Ne Carded vs Combed Cotton Ring Spun Yarns',
                'Qualitative & Quantitative Fiber Blend Analysis of Polyester-Cotton (PC 65:35) Fabric Sample',
                'Blowroom Cleaning Efficiency & Carding Sliver Uniformity Assessment in Spinning Mill Simulation'
            ],
            'career_roles': ['Spinning Technologist Trainee', 'Yarn Testing Lab Officer', 'Quality Control Inspector'],
            'duration_info': '45 Days / 6 Months Industrial Spinning Exposure'
        },
        {
            'id': 'dyeing-chemical-finishing',
            'slug': 'dyeing-chemical-finishing',
            'title': 'Fabric Dyeing, Chemical Finishing & Quality Control',
            'hindi_title': 'फैब्रिक डाइंग, केमिकल फिनिशिंग एवं क्वालिटी कंट्रोल',
            'icon': 'fas fa-flask-vial',
            'category': 'Textile Chemistry & Wet Processing',
            'highlight': 'Essential Processing Domain',
            'short_desc': 'Pre-treatment (desizing, scouring, bleaching, mercerization), dyeing with reactive/vat/disperse dyes in jigger & winch machines, functional finishes (water-repellent, anti-microbial, flame-retardant), and lab color matching.',
            'modules': [
                'Fabric Pre-Treatment: Singeing, Enzymatic Desizing, Alkaline Scouring, Hydrogen Peroxide Bleaching & Mercerization',
                'Dye Chemistry & Application: Reactive Dyes for Cotton, Disperse Dyes for Polyester, Acid Dyes for Wool & Silk, Vat Dyes',
                'Industrial Dyeing Machinery: Jigger Dyeing Machine, Winch, Soft-Flow Jet Dyeing Machine, Beam Dyeing Machines',
                'Color Matching & Spectrophotometry: Computer Color Matching (CCM), Delta E Color Difference, Recipe Formulation',
                'Functional Chemical Finishes: Resin Finishing (Crease Recovery), Water Repellent (DWR), Anti-Microbial & Flame Retardant',
                'Textile Quality Testing: Color Fastness to Washing (ISO 105-C06), Rubbing (Crockmeter), Perspiration, Light & GSM'
            ],
            'tools': ['Lab High-Temperature Dyeing Bath', 'Spectrophotometer', 'Rotary Crockmeter', 'Washing Fastness Tester'],
            'projects': [
                'Recipe Formulation & Level Dyeing of 100% Cotton Knitted Fabric using Cold/Hot Brand Reactive Dyes',
                'Application & Evaluation of Water Repellent Fluorocarbon Chemical Finish on Polyester Outerwear Fabric',
                'Complete Colorfastness Audit (Wash Fastness & Dry/Wet Rub Fastness Rating) for Export Fabric Lot'
            ],
            'career_roles': ['Dyeing Master Trainee', 'Textile Wet Processing Chemist', 'Fabric Quality Assurance Executive'],
            'duration_info': '45 Days / 6 Months Wet Processing Lab'
        }
    ]
}

def get_trainings_context():
    """
    Returns full context dictionary for rendering the Trainings & Courses portal.
    """
    return {
        'programs_data': PROGRAMS_DATA,
        'branches_data': BRANCHES_DATA,
        'technologies_data': TECHNOLOGIES_DATA,
        'programs_json': json.dumps(PROGRAMS_DATA),
        'branches_json': json.dumps(BRANCHES_DATA),
        'technologies_json': json.dumps(TECHNOLOGIES_DATA)
    }
