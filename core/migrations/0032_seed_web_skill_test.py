from decimal import Decimal
from django.db import migrations


def seed_web_skill_test(apps, schema_editor):
    TestCategory = apps.get_model('core', 'TestCategory')
    TestSubject = apps.get_model('core', 'TestSubject')
    Test = apps.get_model('core', 'Test')
    Question = apps.get_model('core', 'Question')
    AnswerOption = apps.get_model('core', 'AnswerOption')

    category, _ = TestCategory.objects.get_or_create(
        slug='web-development',
        defaults={
            'name': 'Web Development',
            'icon_class': 'fas fa-code',
            'description': 'Frontend and Full-Stack Web Development skill assessments covering HTML5, CSS3, and JavaScript.',
            'display_order': 1,
            'is_active': True,
        },
    )

    subjects_spec = [
        {
            'slug': 'html',
            'name': 'HTML',
            'icon_class': 'fab fa-html5',
            'badge_color': '#E34F26',
            'description': 'HyperText Markup Language fundamentals for semantic, accessible web documents.',
            'topics': 'Basic HTML Structure, HTML Tags, Forms, Input Types, Tables, Links and Images, Semantic HTML',
            'display_order': 1,
        },
        {
            'slug': 'css',
            'name': 'CSS',
            'icon_class': 'fab fa-css3-alt',
            'badge_color': '#1572B6',
            'description': 'Cascading Style Sheets for modern layout, styling, and responsive web design.',
            'topics': 'CSS Selectors, Colors and Background, Margin and Padding, Flexbox, Grid, Position, Responsive Design',
            'display_order': 2,
        },
        {
            'slug': 'javascript',
            'name': 'JavaScript',
            'icon_class': 'fab fa-js-square',
            'badge_color': '#D97706',
            'description': 'Core JavaScript programming, DOM manipulation, events, and control flow.',
            'topics': 'Variables, Data Types, Functions, Arrays, Objects, DOM, Events, Loops, Conditional Statements',
            'display_order': 3,
        },
    ]

    subject_objs = {}
    for spec in subjects_spec:
        subj, _ = TestSubject.objects.get_or_create(
            slug=spec['slug'],
            defaults={
                'name': spec['name'],
                'icon_class': spec['icon_class'],
                'badge_color': spec['badge_color'],
                'description': spec['description'],
                'topics': spec['topics'],
                'display_order': spec['display_order'],
                'is_active': True,
            },
        )
        subject_objs[spec['slug']] = subj

    test_obj, created = Test.objects.get_or_create(
        slug='web-development-skill-assessment',
        defaults={
            'category': category,
            'title': 'Web Development Skill Assessment (HTML, CSS & JavaScript)',
            'short_description': (
                'Evaluate your practical frontend engineering skills across HTML5, CSS3, and JavaScript. '
                'Score 40% or above to earn an official Maurya Technical verified PDF Certificate.'
            ),
            'instructions': (
                "Read every question carefully before selecting your answer.\n"
                "This assessment contains 30 Multiple Choice Questions covering HTML, CSS, and JavaScript.\n"
                "Each question carries 1 mark with no negative marking.\n"
                "Do not refresh or close the browser tab while the countdown timer is running.\n"
                "Your test will automatically submit when the timer reaches 00:00.\n"
                "Students scoring 40% or higher will immediately unlock their verified PDF Certificate."
            ),
            'eligibility': 'B.Tech / Polytechnic / BCA / MCA / B.Sc (CS/IT) & Freshers',
            'duration_minutes': 30,
            'passing_percentage': Decimal('40.00'),
            'enable_negative_marking': False,
            'negative_marks_per_wrong': Decimal('0.00'),
            'allow_multiple_attempts': True,
            'shuffle_questions': False,
            'show_result_details': True,
            'show_on_home': True,
            'is_published': True,
            'is_active': True,
            'display_order': 1,
        },
    )
    test_obj.subjects.add(subject_objs['html'], subject_objs['css'], subject_objs['javascript'])

    if test_obj.questions.exists():
        return

    questions_data = [
        # ---------------- HTML (10 Questions) ----------------
        (
            'html',
            'Which declaration must appear at the very top of an HTML5 document to ensure standards mode rendering?',
            ['<!DOCTYPE html>', '<html version="5.0">', '<meta charset="html5">', '<head doctype="html">'],
            0,
            '<!DOCTYPE html> tells the browser to render the page in HTML5 standards mode.',
        ),
        (
            'html',
            'Which HTML tag is used to define the largest and most important section heading on a webpage?',
            ['<heading>', '<h6>', '<h1>', '<head>'],
            2,
            '<h1> defines the highest-level heading, whereas <h6> defines the lowest-level heading.',
        ),
        (
            'html',
            'In an HTML <form>, which attribute specifies the URL where the form data will be sent upon submission?',
            ['method', 'action', 'enctype', 'target'],
            1,
            'The action attribute defines the server endpoint URL that receives the submitted form data.',
        ),
        (
            'html',
            'Which <input> type automatically validates that the entered text follows a valid email address format?',
            ['type="text"', 'type="mail"', 'type="email"', 'type="address"'],
            2,
            '<input type="email"> enables built-in browser validation and appropriate mobile keyboards for email addresses.',
        ),
        (
            'html',
            'Which HTML tag is used to define a header cell inside an HTML table?',
            ['<td>', '<th>', '<tr>', '<thead>'],
            1,
            '<th> defines a table header cell (bold and centered by default), while <td> defines a standard data cell.',
        ),
        (
            'html',
            'Which attribute on an <a> tag makes a hyperlink open in a new browser tab or window?',
            ['href="_new"', 'rel="external"', 'target="_blank"', 'open="tab"'],
            2,
            'Setting target="_blank" instructs the browser to open the linked document in a new tab or window.',
        ),
        (
            'html',
            'Which attribute on an <img> tag provides alternative text for screen readers and when the image fails to load?',
            ['title', 'alt', 'caption', 'aria-src'],
            1,
            'The alt attribute is mandatory for accessibility and displays fallback text if the image cannot load.',
        ),
        (
            'html',
            'Which semantic HTML5 element is specifically intended to wrap the primary navigation links of a site?',
            ['<div class="menu">', '<section>', '<nav>', '<aside>'],
            2,
            '<nav> semantically represents a section of a page containing major navigation links.',
        ),
        (
            'html',
            'Which semantic HTML5 element represents self-contained content such as a blog post or news card that can be distributed independently?',
            ['<article>', '<span>', '<header>', '<fieldset>'],
            0,
            '<article> represents independent, self-contained content like a forum post, article, or product card.',
        ),
        (
            'html',
            'Which HTML tag creates a numbered (ordered) list of items?',
            ['<ul>', '<dl>', '<ol>', '<list>'],
            2,
            '<ol> creates an ordered (numbered) list, while <ul> creates an unordered (bulleted) list.',
        ),
        # ---------------- CSS (10 Questions) ----------------
        (
            'css',
            'Which CSS selector targets every HTML element that has the class attribute "btn-primary"?',
            ['#btn-primary', '.btn-primary', '*btn-primary', 'btn-primary'],
            1,
            'A leading dot (.) selects elements by class name, while (#) selects by unique id.',
        ),
        (
            'css',
            'Which CSS selector has the highest specificity among the following?',
            ['div p', '.card-title', '#mainHeader', '*'],
            2,
            'ID selectors (#mainHeader) have higher specificity than class selectors (.card-title) and element selectors (div p).',
        ),
        (
            'css',
            'Which CSS property sets the background color of an element?',
            ['color', 'bgcolor', 'background-color', 'fill-color'],
            2,
            'background-color sets the background fill color, whereas color sets the foreground text color.',
        ),
        (
            'css',
            'In the CSS Box Model, which property adds space INSIDE the border, between the content and the border?',
            ['margin', 'padding', 'outline', 'gap'],
            1,
            'Padding creates space inside the border around the content; margin creates space outside the border.',
        ),
        (
            'css',
            'When using Flexbox (display: flex), which property aligns flex items horizontally along the main axis (in default row direction)?',
            ['align-items', 'justify-content', 'place-self', 'flex-wrap'],
            1,
            'justify-content aligns items along the main axis, while align-items aligns them along the cross axis.',
        ),
        (
            'css',
            'Which CSS Flexbox property allows flex items to wrap onto multiple lines instead of shrinking onto a single line?',
            ['flex-flow: nowrap', 'flex-wrap: wrap', 'flex-direction: column', 'overflow: wrap'],
            1,
            'flex-wrap: wrap allows flex items to break onto multiple rows or columns when space runs out.',
        ),
        (
            'css',
            'In CSS Grid, which declaration creates 3 equal-width responsive columns?',
            [
                'grid-template-columns: repeat(3, 1fr);',
                'grid-columns: 3 equal;',
                'display: flex-grid(3);',
                'grid-template-rows: 33% 33% 33%;',
            ],
            0,
            'repeat(3, 1fr) divides available grid container space into three equal fractional columns.',
        ),
        (
            'css',
            'Which CSS position value positions an element relative to the browser viewport so it stays fixed even when scrolling?',
            ['position: relative', 'position: absolute', 'position: fixed', 'position: static'],
            2,
            'position: fixed anchors the element relative to the viewport and keeps it in place during page scrolling.',
        ),
        (
            'css',
            'Which CSS at-rule is used to apply responsive styles based on screen width or device characteristics?',
            ['@import', '@keyframes', '@media', '@supports'],
            2,
            '@media queries let you apply CSS rules conditionally for different viewport widths (mobile, tablet, desktop).',
        ),
        (
            'css',
            'What does setting box-sizing: border-box; do to an HTML element?',
            [
                'Excludes padding and border from width and height',
                'Includes padding and border within the declared width and height',
                'Automatically centers the element horizontally',
                'Removes default browser margins',
            ],
            1,
            'With border-box, declared width and height include content, padding, and border, making layouts predictable.',
        ),
        # ---------------- JavaScript (10 Questions) ----------------
        (
            'javascript',
            'Which keyword declares a block-scoped variable whose reference cannot be reassigned?',
            ['var', 'let', 'const', 'static'],
            2,
            'const creates a block-scoped constant binding that cannot be reassigned after initialization.',
        ),
        (
            'javascript',
            'What is the output of typeof "Maurya Technical" in JavaScript?',
            ['"text"', '"varchar"', '"string"', '"char"'],
            2,
            'String literals in JavaScript return "string" when evaluated with the typeof operator.',
        ),
        (
            'javascript',
            'Which syntax correctly defines a JavaScript arrow function that returns the square of x?',
            ['const sq = x => x * x;', 'function => sq(x) { x * x }', 'arrow sq(x) = x * x;', 'let sq = (x) := x * x;'],
            0,
            'Arrow functions use => and support concise implicit return when written without curly braces.',
        ),
        (
            'javascript',
            'Which Array method adds one or more elements to the END of an array and returns the new length?',
            ['shift()', 'unshift()', 'push()', 'pop()'],
            2,
            'Array.prototype.push() appends elements to the end of an array; pop() removes the last element.',
        ),
        (
            'javascript',
            'Given const student = { name: "Aarav", branch: "CSE" }; how do you access the branch value?',
            ['student->branch', 'student.branch', 'student::branch', 'student(branch)'],
            1,
            'Object properties in JavaScript are accessed using dot notation (student.branch) or bracket notation (student["branch"]).',
        ),
        (
            'javascript',
            'Which DOM method returns the FIRST element in the document that matches a specified CSS selector?',
            ['document.getElementsByClassName()', 'document.querySelector()', 'document.querySelectorAll()', 'document.findElement()'],
            1,
            'document.querySelector() returns the first matching Element, whereas querySelectorAll() returns a NodeList of all matches.',
        ),
        (
            'javascript',
            'Which method attaches an event handler to a DOM element without overwriting existing listeners?',
            ['element.onClick()', 'element.attachEvent()', 'element.addEventListener()', 'element.listen()'],
            2,
            'addEventListener("click", handler) is the standard DOM method to register one or multiple event listeners.',
        ),
        (
            'javascript',
            'How many times will the loop for (let i = 0; i < 5; i++) { ... } execute?',
            ['4 times', '5 times', '6 times', 'Infinite times'],
            1,
            'i takes values 0, 1, 2, 3, and 4 — executing the loop body 5 times before i < 5 becomes false.',
        ),
        (
            'javascript',
            'What is the key difference between == and === in JavaScript conditional statements?',
            [
                '== compares only types; === compares only values',
                '=== checks both value and data type without type coercion',
                '== is faster and stricter than ===',
                'There is no difference in modern JavaScript',
            ],
            1,
            'Strict equality (===) returns true only when both operands have the same value AND the same type.',
        ),
        (
            'javascript',
            'Which method inside an event listener stops the default browser action (such as form reload on submit)?',
            ['event.stopAction()', 'event.cancelDefault()', 'event.preventDefault()', 'event.returnFalse()'],
            2,
            'event.preventDefault() prevents the browser default behavior for that event, such as submitting/reloading a form.',
        ),
    ]

    for idx, (subj_slug, q_text, options, correct_idx, explanation) in enumerate(questions_data, start=1):
        q = Question.objects.create(
            test=test_obj,
            subject=subject_objs[subj_slug],
            question_type='mcq',
            question_text=q_text,
            marks=Decimal('1.00'),
            explanation=explanation,
            order=idx,
            is_active=True,
        )
        for opt_idx, opt_text in enumerate(options, start=1):
            AnswerOption.objects.create(
                question=q,
                option_text=opt_text,
                is_correct=(opt_idx - 1 == correct_idx),
                order=opt_idx,
            )


def unseed_web_skill_test(apps, schema_editor):
    Test = apps.get_model('core', 'Test')
    TestSubject = apps.get_model('core', 'TestSubject')
    Test.objects.filter(slug='web-development-skill-assessment').delete()
    TestSubject.objects.filter(slug__in=['html', 'css', 'javascript']).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0031_skill_test_profiles_subjects_certificates'),
    ]

    operations = [
        migrations.RunPython(seed_web_skill_test, unseed_web_skill_test),
    ]
