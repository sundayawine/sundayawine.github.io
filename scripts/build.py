#!/usr/bin/env python3
"""Generate search-friendly, dependency-free static pages from content/site.json."""
from pathlib import Path
from datetime import datetime, timezone
import html, json, re, urllib.parse

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / 'content/site.json').read_text(encoding='utf-8'))
P = DATA['profile']
SITE = 'https://sundayawine.github.io/'


def e(value):
    return html.escape(str(value or ''), quote=True)


def good(url):
    u = str(url or '').strip()
    return u if u.startswith(('https://', 'http://', 'mailto:')) else ''


def anchor(url, label, cls='', new=False):
    url = good(url)
    if not url:
        return ''
    rel = ' target="_blank" rel="noopener noreferrer"' if new else ''
    return f'<a href="{e(url)}" class="{e(cls)}"{rel}>{e(label)}</a>'


def cv_href(prefix=''):
    """Validated relative PDF path; deployed alongside site, no third-party host."""
    value = str(P.get('cv') or '').strip()
    if value.startswith('files/') and value.endswith('.pdf') and '..' not in value and chr(92) not in value:
        return prefix + value
    return ''


def cv_anchor(prefix='', label='Download résumé / CV ↗', cls='button button-outline'):
    href = cv_href(prefix)
    return f'<a href="{e(href)}" class="{e(cls)}" target="_blank" rel="noopener noreferrer">{e(label)}</a>' if href else ''


def socials():
    # Deliberately use named author search where an exact profile URL is not known.
    return [
      ('GitHub', good(P.get('github'))),
      ('LinkedIn', good(P.get('linkedin')) or 'https://www.linkedin.com/search/results/people/?keywords=Sunday%20Awine'),
      ('Google Scholar', good(P.get('scholar')) or 'https://scholar.google.com/scholar?q=%22Sunday+J.+Awine%22'),
      ('ORCID', good(P.get('orcid'))),
    ]


def nav(page, prefix):
    links = [('Home','index.html','home'), ('Research','research.html','research'), ('Publications','publications.html','publications'), ('Projects','projects.html','projects'), ('Achievements','achievements.html','achievements'), ('About','about.html','about')]
    lis = ''.join(f'<a href="{prefix}{url}" {"aria-current=\"page\"" if page == key else ""}>{name}</a>' for name,url,key in links)
    return f'''<a class="skip-link" href="#content">Skip to content</a>
<header class="header"><div class="wrap header-inner">
 <a href="{prefix}index.html" class="wordmark" aria-label="Sunday Awine, home"><span class="mark">s<span class="mark-dot">.</span></span><span>Sunday Awine</span></a>
 <nav class="nav" id="site-nav" aria-label="Primary navigation">{lis}<a href="{prefix}cv.html" class="nav-cv">Résumé / CV <span aria-hidden="true">↗</span></a><a href="{prefix}contact.html" class="nav-contact" {"aria-current=\"page\"" if page == 'contact' else ''}>Contact <span aria-hidden="true">↗</span></a></nav>
 <div class="header-tools"><button class="theme-toggle" type="button" aria-label="Toggle color theme" title="Toggle light and dark theme"><span aria-hidden="true">◐</span></button><button class="menu-toggle" type="button" aria-label="Open menu" aria-controls="site-nav" aria-expanded="false"><span></span><span></span></button></div>
</div></header>'''


def footer(prefix):
    s = ' '.join(anchor(url, f'{name} ↗', 'footer-link', True) for name, url in socials()) + (f' <a class="footer-link" href="{e(cv_href(prefix))}" target="_blank" rel="noopener noreferrer">Résumé / CV ↗</a>' if cv_href(prefix) else '')
    return f'''<footer class="footer"><div class="wrap"><div class="footer-upper"><div><p class="overline">Let's connect</p><h2>Ideas are better<br><em>in conversation.</em></h2><a class="inline-arrow" href="mailto:{e(P['email'])}">{e(P['email'])} <span aria-hidden="true">↗</span></a></div><div class="footer-links"><p class="micro-label">Around the web</p>{s}</div></div><div class="footer-bottom"><span>© {datetime.now().year} Sunday Awine</span><span>Research, publications &amp; selected work</span><a href="{prefix}index.html">Back to top ↑</a></div></div></footer>'''


def shell(page, title, description, body, prefix='', canonical='', extra_json=None):
    uri = SITE + (canonical or (page + '.html' if page != 'home' else ''))
    same = [url for name,url in socials() if name in ('GitHub','ORCID') or (name == 'LinkedIn' and P.get('linkedin')) or (name == 'Google Scholar' and P.get('scholar'))]
    person = {'@context':'https://schema.org','@type':'Person','name':P['name'], 'alternateName':P['publication_name'], 'url': SITE, 'jobTitle':'Graduate Researcher', 'affiliation':{'@type':'CollegeOrUniversity','name':P['institution']}, 'description':P['intro'], 'sameAs':same, 'knowsAbout':P['research_interests']}
    data_script = json.dumps(person, ensure_ascii=False).replace('</', '<\\/')
    return f'''<!doctype html>
<html lang="en"><head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark"><meta name="theme-color" content="#f6f5f0">
<title>{e(title)} | Sunday Awine</title><meta name="description" content="{e(description)}">
<link rel="canonical" href="{e(uri)}"><meta name="robots" content="index, follow">
<meta property="og:type" content="website"><meta property="og:site_name" content="Sunday Awine"><meta property="og:title" content="{e(title)} | Sunday Awine"><meta property="og:description" content="{e(description)}"><meta property="og:url" content="{e(uri)}">
<meta name="twitter:card" content="summary"><link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;450;500;550;600;650;700&family=IBM+Plex+Mono:wght@400;500;600&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,500;0,8..60,600;1,8..60,400;1,8..60,500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{prefix}css/style.css"><script src="{prefix}js/site.js" defer></script>
<script type="application/ld+json">{data_script}</script>
</head><body>{nav(page,prefix)}<main id="content">{body}</main>{footer(prefix)}</body></html>'''


def headnote(kicker, title, intro=''):
    return f'''<section class="page-top"><div class="wrap"><p class="eyebrow"><span class="tiny-square"></span> {e(kicker)}</p><h1>{title}</h1>{f'<p class="page-intro">{e(intro)}</p>' if intro else ''}</div></section>'''


def paper_links(p, detailed=False):
    actions=[]
    if good(p.get('url')):
        actions.append(anchor(p['url'], 'Read paper ↗', 'text-link', True))
    if good(p.get('pdf')) and p['pdf'] != p.get('url'):
        actions.append(anchor(p['pdf'], 'PDF ↗', 'subtle-link', True))
    if not good(p.get('url')) and good(p.get('program')):
        actions.append(anchor(p['program'], 'Conference listing ↗', 'subtle-link', True))
    return '<span class="publication-actions">' + ''.join(actions) + '</span>' if actions else '<span class="publication-unlinked">Link forthcoming</span>'


def publication(p, small=False):
    return f'''<article class="publication" data-kind="{e(p['topic'])}" data-search="{e(' '.join([p['title'],p['authors'],p['venue'],p['status'],p['topic']]).lower())}">
<div class="publication-left"><span class="publication-number">{e(p['year'])}</span><span class="pub-status">{e(p['status'])}</span></div>
<div class="publication-main"><p class="pub-venue">{e(p['venue'])}</p><h3>{e(p['title'])}</h3><p class="pub-authors">{e(p['authors'])}</p>{'' if small else f'<p class="pub-summary">{e(p["summary"])}</p>'}{paper_links(p)}</div>
</article>'''


def project_card(p, prefix=''):
    count = {'sage':'01','sand':'02','blue':'03','lilac':'04','rose':'05'}.get(p.get('theme'),'·')
    return f'''<article class="project-card theme-{e(p.get('theme','sage'))}" data-kind="{e(p['category'])}" data-search="{e(' '.join([p['name'],p['subtitle'],p['category'],p['summary'],' '.join(p['technologies'])]).lower())}">
<div class="project-art" aria-hidden="true"><div class="art-orbit art-orbit-one"></div><div class="art-orbit art-orbit-two"></div><div class="art-axis"></div><span class="art-index">{count} / RESEARCH</span><span class="art-monogram">{e(p['name'][:3].upper())}</span></div>
<div class="project-card-body"><div class="project-meta"><span>{e(p['category'])}</span><span>{e(p['year'])}</span></div><h3>{e(p['name'])}</h3><p class="project-subtitle">{e(p['subtitle'])}</p><p class="project-summary">{e(p['summary'])}</p><a class="project-explore" href="{prefix}projects/{e(p['slug'])}.html">Explore project <span aria-hidden="true">↗</span></a></div></article>'''


def get_paper(paper_id):
    return next((p for p in DATA['publications'] if p['id'] == paper_id), None)


pubs = DATA['publications']
projects = DATA['projects']
ach = sorted(DATA['achievements'],key=lambda item:item['date'], reverse=True)
selected_pubs = [p for p in pubs if p.get('featured')][:3]
featured_projects = [p for p in projects if p.get('featured')][:3]

hero = f'''<section class="hero"><div class="wrap hero-layout"><div class="hero-copy"><p class="eyebrow"><span class="tiny-square"></span> FLORIDA A&amp;M UNIVERSITY <span class="eyebrow-sep">/</span> GRADUATE RESEARCHER</p>
<p class="hero-introline">Hello, I'm</p><h1>Sunday <span class="last-name">Awine<span class="hero-period">.</span></span></h1>
<p class="hero-focus">Cloud computing <span class="center-dot">·</span> Distributed systems <span class="center-dot">·</span> Intelligent infrastructure</p>
<p class="hero-description">{e(P['intro'])}</p>
<div class="hero-buttons"><a class="button button-main" href="publications.html">View publications <span aria-hidden="true">↗</span></a><a class="button button-outline" href="projects.html">Explore my work <span aria-hidden="true">↗</span></a><a class="button button-cv" href="{e(cv_href())}" target="_blank" rel="noopener noreferrer" aria-label="Open my résumé and CV as a PDF">Résumé / CV <span aria-hidden="true">↗</span></a></div>
<div class="hero-social-panel"><p class="hero-social-title">Professional profiles</p><div class="hero-social">{''.join(anchor(url, name+' ↗','hero-social-link',True) for name,url in socials())}</div></div>
</div><div class="portrait-column"><div class="portrait-corner"></div><div class="portrait-shell"><img src="assets/portrait-placeholder.svg" data-profile-photo="{e(P['photo'])}" alt="Portrait of Sunday Awine" width="720" height="880" fetchpriority="high"><div class="portrait-caption"><span>Sunday Awine</span><span>FAMU · Tallahassee, FL</span></div></div><div class="side-stamp" aria-hidden="true">RESEARCH / 2026</div></div></div>
<div class="wrap hero-bottom"><span class="hero-bottom-label">Currently exploring</span><span>Adaptive scheduling</span><span>Topology-aware systems</span><span>Trustworthy computing</span><span class="hero-bottom-arrow">↓</span></div></section>'''

home_research = '''<section class="section home-focus"><div class="wrap"><div class="section-head"><div><p class="eyebrow">01 / THE WORK</p><h2>Research with a<br><em>systems perspective.</em></h2></div><p>I work across scheduling algorithms, distributed infrastructure, and machine learning — with an emphasis on implementation and measurable systems behavior.</p></div><div class="focus-grid"><article class="focus-item"><span class="focus-no">01</span><h3>Distributed &amp; cloud systems</h3><p>Resource allocation, task placement, cloud-native orchestration, and real-time stream processing.</p></article><article class="focus-item"><span class="focus-no">02</span><h3>Learning for infrastructure</h3><p>Reinforcement learning and adaptive decisions for heterogeneous, dynamic computing environments.</p></article><article class="focus-item"><span class="focus-no">03</span><h3>Efficient &amp; secure computing</h3><p>Energy-aware GPU clusters, edge intelligence, and practical cybersecurity research.</p></article></div></div></section>'''

home_projects = f'''<section class="section section-tinted"><div class="wrap"><div class="section-head section-head-middle"><div><p class="eyebrow">02 / SELECTED PROJECTS</p><h2>From questions<br><em>to working systems.</em></h2></div><a href="projects.html" class="inline-arrow">All projects <span aria-hidden="true">↗</span></a></div><div class="project-grid">{''.join(project_card(p) for p in featured_projects)}</div></div></section>'''
home_papers = f'''<section class="section"><div class="wrap"><div class="section-head section-head-middle"><div><p class="eyebrow">03 / PUBLICATIONS</p><h2>Selected <em>writing.</em></h2></div><a class="inline-arrow" href="publications.html">Full publication list <span aria-hidden="true">↗</span></a></div><div class="publication-list">{''.join(publication(p,True) for p in selected_pubs)}</div></div></section>'''
home_news = f'''<section class="section section-news"><div class="wrap"><div class="news-layout"><div><p class="eyebrow">04 / MILESTONES</p><h2>In the <em>meantime.</em></h2><p class="section-muted">Selected news, awards, and academic milestones.</p><a href="achievements.html" class="inline-arrow">Full timeline ↗</a></div><div class="news-list">{''.join(f'<div class="news-row"><time>{e(item["date"].replace("-"," / "))}</time><div><span class="news-tag">{e(item["type"])}</span><h3>{e(item["title"])}</h3></div></div>' for item in ach[:4])}</div></div></div></section>'''
(ROOT / 'index.html').write_text(shell('home','Researcher in Cloud & Distributed Systems','Sunday Awine is a graduate researcher at Florida A&M University working on cloud resource scheduling, distributed systems, reinforcement learning, and cybersecurity.', hero + home_research + home_projects + home_papers + home_news,canonical=''),encoding='utf-8')

# RESEARCH
research_html = headnote('RESEARCH AGENDA','Systems that <em>adapt.</em>','My research asks how dynamic computing systems can make good decisions with limited resources, changing workloads, and real performance constraints.')
research_html += '''<section class="section section-compact"><div class="wrap"><div class="research-statement"><p class="overline">The central question</p><p>How can we make large-scale infrastructure <em>more adaptive, efficient, and reliable</em> without sacrificing the rigor of system-level evaluation?</p></div><div class="research-list">'''
for idx, (title,desc,terms) in enumerate([
    ('Cloud-native resource management','Task scheduling and resource placement across streaming applications, Kubernetes clusters, and heterogeneous cloud workloads.','Flink · Kubernetes · Scheduling'),
    ('Learning-based systems control','Hierarchical and multi-agent reinforcement learning for decisions under variable load, uncertain state, and competing service objectives.','PPO · DRL · Adaptive control'),
    ('Distributed AI infrastructure','GPU collective communication, energy/performance tradeoffs, and workload-aware infrastructure for data-intensive and learning systems.','GPU clusters · Communication · Efficiency'),
    ('Trustworthy and edge computing','Security-aware cloud operations, deadline-sensitive edge inference, and practical cryptography education.','Edge systems · Security · Post-quantum')],1):
    research_html += f'<div class="research-row"><span class="row-num">0{idx}</span><div><h3>{e(title)}</h3><p>{e(desc)}</p></div><span class="row-terms">{e(terms)}</span></div>'
research_html += '</div><div class="callout-strip"><span>See the implementation side</span><a href="projects.html" class="inline-arrow">View research projects ↗</a></div></div></section>'
(ROOT/'research.html').write_text(shell('research','Research agenda','Research interests and directions of Sunday Awine, including cloud-native resource scheduling, deep reinforcement learning, GPU efficiency and secure computing.',research_html),encoding='utf-8')

# PUBLICATIONS
pub_html = headnote('PUBLICATIONS & PAPERS','Published <em>work.</em>','Peer-reviewed publications and accepted research, with direct paper links wherever a public version is available.')
pub_html += '<section class="section section-compact"><div class="wrap"><div class="filter-bar"><label class="searchbox"><span aria-hidden="true">⌕</span><input type="search" data-search-input placeholder="Search titles, venues, authors…" aria-label="Search publications"></label><div class="filter-pills" role="group" aria-label="Filter publications"><button class="filter-btn active" data-filter="all" aria-pressed="true">All</button><button class="filter-btn" data-filter="Cloud Systems" aria-pressed="false">Cloud systems</button><button class="filter-btn" data-filter="AI Infrastructure" aria-pressed="false">AI infrastructure</button><button class="filter-btn" data-filter="Security" aria-pressed="false">Security</button></div></div><div class="publication-list filter-list">'
for item in pubs:
    pub_html += publication(item)
pub_html += '</div><p class="empty-message" hidden>No publications match that search.</p><div class="note-block"><strong>A note on links.</strong> “Read paper” opens the corresponding publication. Accepted work without a public paper is identified separately rather than linked to an unrelated document.</div></div></section>'
(ROOT/'publications.html').write_text(shell('publications','Publications','Publications by Sunday Awine in IEEE CLOUD, IEEE ICC, ACMSE, IEEE ICCCBDA, ICPADS, IEEE BigData and related venues.',pub_html),encoding='utf-8')

# PROJECTS
pro_html = headnote('PROJECTS & SOFTWARE','Building, testing,<br><em>learning.</em>','Selected research prototypes and published projects, from cloud scheduling to GPU efficiency and post-quantum education.')
pro_html += '<section class="section section-compact"><div class="wrap"><div class="filter-bar"><label class="searchbox"><span aria-hidden="true">⌕</span><input type="search" data-search-input placeholder="Find a project, system, or technology…" aria-label="Search projects"></label><div class="filter-pills" role="group" aria-label="Filter projects"><button class="filter-btn active" data-filter="all" aria-pressed="true">All</button><button class="filter-btn" data-filter="Distributed Systems" aria-pressed="false">Distributed systems</button><button class="filter-btn" data-filter="Cloud Computing" aria-pressed="false">Cloud</button><button class="filter-btn" data-filter="AI Infrastructure" aria-pressed="false">AI infrastructure</button><button class="filter-btn" data-filter="Security" aria-pressed="false">Security</button></div></div><div class="project-grid filter-list">'+ ''.join(project_card(p) for p in projects) + '</div><p class="empty-message" hidden>No projects match that search.</p></div></section>'
(ROOT/'projects.html').write_text(shell('projects','Projects','Research projects of Sunday Awine in distributed computing, cloud scheduling, machine learning, GPU clusters and cybersecurity.',pro_html),encoding='utf-8')

# PROJECT DETAIL
proj_dir = ROOT/'projects'
proj_dir.mkdir(exist_ok=True)
for proj in projects:
    linked = get_paper(proj.get('paper_id'))
    related = ''
    if linked:
        related=f'<div class="detail-paper"><p class="eyebrow">RELATED PUBLICATION</p><h3>{e(linked["title"])}</h3><p>{e(linked["venue"])} · {e(linked["year"])}</p>{paper_links(linked)}</div>'
    elif proj.get('repo'):
        related=anchor(proj['repo'],'View source code ↗','inline-arrow',True)
    details=f'''<section class="detail-hero"><div class="wrap"><a class="back-link" href="../projects.html">← All projects</a><p class="eyebrow">{e(proj['category'])} / {e(proj['status'])}</p><h1>{e(proj['name'])}<span>.</span></h1><p class="detail-subtitle">{e(proj['subtitle'])}</p><div class="detail-tags">{''.join(f'<span>{e(t)}</span>' for t in proj['technologies'])}</div></div></section><section class="section section-compact"><div class="wrap detail-grid"><div><p class="overline">Overview</p><h2 class="detail-quote">{e(proj['summary'])}</h2></div><div class="detail-body"><div><h3>Problem</h3><p>{e(proj['challenge'])}</p></div><div><h3>Approach</h3><p>{e(proj['approach'])}</p></div><div><h3>Current status</h3><p>{e(proj['outcome'])}</p></div>{related}</div></div></section><section class="section section-tinted section-compact"><div class="wrap"><div class="related-bottom"><div><p class="eyebrow">EXPLORE MORE</p><h2>Beyond this <em>project.</em></h2></div><a href="../publications.html" class="inline-arrow">Browse publications ↗</a><a href="../projects.html" class="inline-arrow">Other projects ↗</a></div></div></section>'''
    (proj_dir/f'{proj["slug"]}.html').write_text(shell('project',proj['name']+' — Research project',proj['summary'],details,prefix='../',canonical='projects/'+proj['slug']+'.html'),encoding='utf-8')

# ACHIEVEMENTS
ach_html = headnote('NEWS & RECOGNITION','A record of <em>progress.</em>','Selected milestones across research, scholarships, academic service, and education. New achievements are added here as they happen.')
ach_html += '<section class="section section-compact"><div class="wrap"><div class="timeline">'
for item in ach:
    u = good(item.get('url'))
    lnk = anchor(u,'Source ↗','timeline-link',True) if u else ''
    ach_html += f'<article class="timeline-item"><div class="timeline-date"><time datetime="{e(item["date"])}">{e(item["date"].replace("-"," / "))}</time></div><div class="timeline-main"><span class="news-tag">{e(item["type"])}</span><h2>{e(item["title"])}</h2><p>{e(item["description"])}</p>{lnk}</div></article>'
ach_html += '</div></div></section>'
(ROOT/'achievements.html').write_text(shell('achievements','Achievements & News','Academic achievements and research milestones of Sunday Awine: IEEE publications, NSF Student Travel Grant, Google Scholarship and FAMU degree.',ach_html),encoding='utf-8')

# ABOUT
about = headnote('ABOUT','Curiosity, rigor,<br><em>and persistence.</em>','My path into distributed computing began in computer science and developed into research on how modern computing systems can operate better.')
about += f'''<section class="section section-compact"><div class="wrap about-grid"><div><p class="overline">Biography</p><h2 class="about-statement">Researching the <em>decisions behind reliable cloud systems.</em></h2><p class="about-cv-link">{cv_anchor('', 'View résumé / CV ↗', 'button button-main')}</p></div><div class="about-prose"><p>I am Sunday J. Awine, an M.S. student in Cybersecurity at Florida A&amp;M University, where I work as a Graduate Research Assistant in cloud systems and machine learning. I earned my B.S. in Computer Science in May 2025, graduating Summa Cum Laude with a 3.7/4.0 GPA.</p><p>My research examines topology-aware multi-agent reinforcement learning, scheduling for heterogeneous cloud resources, and adaptive resource allocation under changing workloads. I implement and evaluate learning-based methods in Python, PyTorch, Kubernetes, Docker, and Apache Flink.</p><p>I have authored and coauthored work presented or accepted at IEEE CLOUD, IEEE ICC, IEEE BigData, IEEE ICPADS, ICCCBDA, ACMSE, and ICAIBD. My broader interests include GPU energy efficiency, cloud-native security, and post-quantum cryptography education.</p><p>Before and alongside research, I supported mathematics instruction at FAMU and reviewed manuscripts for IEEE WF-PST and NETSER 2026.</p></div></div></section>'''
about += '<section class="section section-tinted"><div class="wrap"><div class="section-head"><div><p class="eyebrow">EDUCATION</p><h2>Academic <em>foundation.</em></h2></div></div><div class="credentials">'
for ed in P['education']:
    about += f'<div class="credential"><span class="credential-period">{e(ed["years"])}</span><div><h3>{e(ed["degree"])}</h3><p>{e(ed["school"])}</p><small>{e(ed["detail"])}</small></div></div>'
about += '</div></div></section><section class="section"><div class="wrap"><div class="section-head"><div><p class="eyebrow">EXPERIENCE & SERVICE</p><h2>Roles that <em>shape the work.</em></h2></div></div><div class="credentials">'
for exp in P['experience']:
    about += f'<div class="credential"><span class="credential-period">{e(exp["period"])}</span><div><h3>{e(exp["role"])}</h3><p>{e(exp["organization"])}</p><small>{e(exp["summary"])}</small></div></div>'
about += '</div></div></section>'
# SKILLS, CERTIFICATIONS, HONORS
about += '<section class="section section-tinted"><div class="wrap"><div class="section-head"><div><p class="eyebrow">TECHNICAL TOOLKIT</p><h2>Methods and <em>tools.</em></h2></div></div><div class="skills-grid">'
for category in P.get('skills', []):
    about += f'<div class="skill-group"><h3>{e(category["category"])}</h3><p>{e(" · ".join(category["items"]))}</p></div>'
about += '</div></div></section>'
about += '<section class="section"><div class="wrap"><div class="section-head"><div><p class="eyebrow">HONORS &amp; CERTIFICATION</p><h2>Selected <em>recognition.</em></h2></div></div><div class="credentials">'
for honor in P.get('honors', []):
    about += f'<div class="credential"><span class="credential-period">Recognition</span><div><h3>{e(honor["name"])}</h3><small>{e(honor["detail"])}</small></div></div>'
for cert in P.get('certifications', []):
    about += f'<div class="credential"><span class="credential-period">Certification</span><div><h3>{e(cert["name"])}</h3><small>{e(cert["date"])}</small></div></div>'
about += '</div></div></section>'
(ROOT/'about.html').write_text(shell('about','About','Learn about Sunday Awine, his education at Florida A&M University and research experience in distributed systems and cloud computing.',about),encoding='utf-8')

# CONTACT
contact_html=headnote('CONTACT & PROFILES','Let’s talk <em>research.</em>','I welcome conversations about cloud computing, distributed systems, research collaboration, and technical opportunities.')
contact_html += f'''<section class="section section-compact"><div class="wrap contact-layout"><div><p class="overline">Email</p><a href="mailto:{e(P['email'])}" class="email-large">{e(P['email'])} ↗</a><p class="contact-text">For research questions, collaborations, speaking invitations, or professional opportunities, email is the best place to start.</p>{cv_anchor('', 'Open résumé / CV (PDF) ↗', 'button button-main')}</div><div class="contact-social"><p class="overline">Professional profiles</p>'''
for name,url in socials():
    note = 'Author search' if (name=='Google Scholar' and not P.get('scholar')) else ('People search' if name=='LinkedIn' and not P.get('linkedin') else 'Profile')
    contact_html += f'<a href="{e(url)}" target="_blank" rel="noopener noreferrer"><span>{e(name)}</span><small>{e(note)}</small><b aria-hidden="true">↗</b></a>'
contact_html += '</div></div></section>'
(ROOT/'contact.html').write_text(shell('contact','Contact','Contact Sunday Awine at Florida A&M University, and find his GitHub, Google Scholar, LinkedIn and ORCID links.',contact_html),encoding='utf-8')

# CV / RESUME LANDING PAGE
cv_page = headnote('RÉSUMÉ & CURRICULUM VITAE', 'Experience in <em>one place.</em>', 'Research experience, selected publications, technical skills, academic service, and awards.')
cv_page += f'''<section class="section section-compact"><div class="wrap cv-layout"><div class="cv-toolbar"><div><p class="overline">Updated November 2026</p><h2>Sunday J. Awine</h2><p>Graduate Research Assistant · Florida A&amp;M University</p></div>{cv_anchor('', 'View or download PDF ↗', 'button button-main')}</div><div class="cv-frame"><object data="{e(cv_href())}#view=FitH" type="application/pdf" aria-label="Sunday J. Awine résumé PDF" width="100%" height="100%"><p>PDF preview is not available in this browser. {cv_anchor('', 'Open résumé PDF ↗', 'inline-arrow')}</p></object></div><p class="cv-footnote">This résumé is a two-page PDF. If the embedded viewer does not appear on your device, use the PDF button above.</p></div></section>'''
(ROOT/'cv.html').write_text(shell('cv', 'Résumé & CV', 'View or download the résumé of Sunday J. Awine, graduate researcher at Florida A&M University.', cv_page),encoding='utf-8')

# sitemap, robots, 404 (Google verification file remains untouched)
allpages = [''] + [n+'.html' for n in ['research','publications','projects','achievements','about','cv','contact']] + ['projects/'+p['slug']+'.html' for p in projects]
now = datetime.now(timezone.utc).date().isoformat()
sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{SITE}{e(u)}</loc><lastmod>{now}</lastmod></url>\n' for u in allpages) + '</urlset>\n'
(ROOT/'sitemap.xml').write_text(sitemap,encoding='utf-8')
(ROOT/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n',encoding='utf-8')
(ROOT/'404.html').write_text(shell('404','Page not found','This page could not be found.',f'<section class="page-top"><div class="wrap"><p class="eyebrow">ERROR 404</p><h1>That page <em>moved.</em></h1><p class="page-intro">The address may have changed. You can return to the homepage or explore the latest work.</p><p style="margin-top:2rem"><a class="button button-main" href="index.html">Return home ↗</a></p></div></section>',canonical='404.html'),encoding='utf-8')
print(f'Built {len(allpages)} indexed pages + 404, sitemap, robots.txt')
