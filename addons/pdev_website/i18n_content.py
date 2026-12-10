# -*- coding: utf-8 -*-
"""Traducciones ES→EN del contenido estático del sitio (navegación y páginas).

El idioma base de la BD es en_US, pero el contenido se redactó en español, por
lo que el término "fuente" es el español. Para tener /es en español y /en en
inglés sin romper el idioma por defecto, cada término se aplica en dos lados:

    {'es_MX': {es: es},   # fija el español en el slot es_MX
     'en_US': {es: en}}   # coloca el inglés en el slot base/en_US

Solo se incluyen términos cuyo texto difiere entre idiomas; los que son iguales
(nombres propios, tecnologías, fechas, cifras) se dejan como están.

Cargar/actualizar con la función `load_content_translations` de hooks.py.
"""

# Menú del sitio (website.menu.name)
MENU = {
    "Inicio": "Home",
    "Sobre mí": "About",
    "Servicios": "Services",
    "Portafolio": "Portfolio",
    "Contacto": "Contact",
    "Hablemos": "Let's talk",
}

# Términos de las páginas y el footer (ir.ui.view arch, model_terms)
PAGES = {
    # ── Hero (home) ───────────────────────────────────────────────────────
    "Desarrollador Full-Stack": "Full-Stack Developer",
    "Desarrollo soluciones tecnológicas que": "I build technology solutions that",
    "impulsan negocios": "drive businesses forward",
    "Especialista en Odoo, desarrollo de software y automatización de procesos. Transformo ideas en productos digitales escalables, seguros y de alto impacto.":
        "Specialist in Odoo, software development and process automation. I turn ideas into scalable, secure and high-impact digital products.",
    "Ver proyectos": "View projects",
    "Hablemos": "Let's talk",
    "+8 años de experiencia": "+8 years of experience",
    "Soluciones a la medida": "Tailor-made solutions",
    "Enfoque en resultados": "Results-driven",
    # ── Tecnologías ───────────────────────────────────────────────────────
    "Tecnologías y herramientas que utilizo": "Technologies and tools I use",
    # ── Servicios (home) ──────────────────────────────────────────────────
    "Servicios principales": "Main services",
    "Cómo puedo ayudarte": "How I can help you",
    "Implementación, personalización y soporte de módulos Odoo ERP para optimizar tu negocio.":
        "Implementation, customization and support of Odoo ERP modules to optimize your business.",
    "Aplicaciones web y móviles a la medida, escalables y con las mejores prácticas.":
        "Custom web and mobile applications, scalable and built with best practices.",
    "Automatizo procesos repetitivos para aumentar la productividad y reducir errores.":
        "I automate repetitive processes to boost productivity and reduce errors.",
    "Conectores y APIs robustas para integrar sistemas y servicios de forma segura.":
        "Robust connectors and APIs to integrate systems and services securely.",
    "Infraestructura en la nube, CI/CD, contenedores y monitoreo para despliegues confiables.":
        "Cloud infrastructure, CI/CD, containers and monitoring for reliable deployments.",
    "Ver más": "Learn more",
    "Ver todos los servicios": "View all services",
    # ── Proyectos (home) ──────────────────────────────────────────────────
    "Proyectos destacados": "Featured projects",
    "Soluciones reales, impacto tangible": "Real solutions, tangible impact",
    "Ver todos los proyectos": "View all projects",
    "Desarrollo Web": "Web Development",
    "Automatización": "Automation",
    "Integraciones": "Integrations",
    "Implementación Odoo ERP": "Odoo ERP Implementation",
    "Implementación integral de Odoo para gestión de ventas, inventario, compras y contabilidad.":
        "End-to-end Odoo implementation for sales, inventory, purchasing and accounting.",
    "SEvAC — Sistema de Evaluaciones": "SEvAC — Evaluation System",
    "Plataforma para la evaluación y seguimiento del cumplimiento de la armonización contable en entes públicos.":
        "Platform to assess and track accounting harmonization compliance in public entities.",
    "Automatización RPA": "RPA Automation",
    "Automatización de procesos con UiPath reduciendo tiempos operativos en más de 70%.":
        "Process automation with UiPath, cutting operating times by more than 70%.",
    "API de Servicios": "Services API",
    "Desarrollo de APIs REST para integración con sistemas externos y terceros de forma segura.":
        "REST API development for secure integration with external and third-party systems.",
    "Ver proyecto": "View project",
    # ── Proceso (home) ────────────────────────────────────────────────────
    "Mi proceso de trabajo": "My workflow",
    "Un proceso claro, resultados asegurados": "A clear process, assured results",
    "Entendimiento": "Understanding",
    "Analizo tus necesidades y objetivos para definir la mejor solución.":
        "I analyze your needs and goals to define the best solution.",
    "Planificación": "Planning",
    "Diseño la arquitectura y el plan de trabajo detallado.":
        "I design the architecture and the detailed work plan.",
    "Desarrollo": "Development",
    "Construyo, integro y pruebo la solución de forma iterativa.":
        "I build, integrate and test the solution iteratively.",
    "Entrega": "Delivery",
    "Despliego la solución y me aseguro de que todo funcione perfectamente.":
        "I deploy the solution and make sure everything works flawlessly.",
    "Soporte": "Support",
    "Te acompaño con soporte, mejoras y mantenimiento continuo.":
        "I stay on board with support, improvements and ongoing maintenance.",
    # ── Métricas (home) ───────────────────────────────────────────────────
    "Proyectos completados": "Completed projects",
    "Clientes satisfechos": "Satisfied clients",
    "Años de experiencia": "Years of experience",
    "Reducción promedio en tiempos de procesos": "Average reduction in process times",
    # ── Testimonios (home) ────────────────────────────────────────────────
    "Lo que dicen mis clientes": "What my clients say",
    "Clientes que confían en mi trabajo": "Clients who trust my work",
    "Pachedev nos ayudó a implementar Odoo de forma exitosa. Su profesionalismo, comunicación y conocimiento técnico fueron clave para el éxito del proyecto.":
        "Pachedev helped us implement Odoo successfully. His professionalism, communication and technical expertise were key to the project's success.",
    "Secretario Técnico del CONAC": "Technical Secretary, CONAC",
    "La automatización de procesos que desarrolló nos permitió ahorrar cientos de horas de trabajo al mes y mejorar la calidad de nuestros reportes.":
        "The process automation he developed saved us hundreds of work hours a month and improved the quality of our reports.",
    "Director de Operaciones": "Operations Director",
    "Empresa del sector público": "Public-sector company",
    # ── CTA (home / sobre mí) ─────────────────────────────────────────────
    "¿Tienes un proyecto en mente?": "Have a project in mind?",
    "Hablemos sobre cómo puedo ayudarte a hacerlo realidad.":
        "Let's talk about how I can help you make it happen.",
    "Cuéntame tu proyecto": "Tell me about your project",
    "Hablemos y construyamos algo increíble juntos.":
        "Let's talk and build something great together.",
    "Contáctame ahora": "Contact me now",
    # ── Footer ────────────────────────────────────────────────────────────
    "Desarrollo soluciones tecnológicas que impulsan negocios. Especialista en Odoo, Python y arquitecturas modernas.":
        "I build technology solutions that drive businesses forward. Specialist in Odoo, Python and modern architectures.",
    "Navegación": "Navigation",
    "Inicio": "Home",
    "Sobre mí": "About",
    "Portafolio": "Portfolio",
    "Contacto": "Contact",
    "Desarrollo con Odoo": "Odoo Development",
    "Desarrollo de Software": "Software Development",
    "Consultoría IT": "IT Consulting",
    "Recursos": "Resources",
    "Proyectos": "Projects",
    "Aviso de privacidad": "Privacy Policy",
    "Política de privacidad": "Privacy Policy",
    "Pachedev. Todos los derechos reservados.": "Pachedev. All rights reserved.",
    "Términos y condiciones": "Terms & Conditions",
    "Política de cookies": "Cookie Policy",
    "Preferencias de cookies": "Cookie preferences",
    "Actualizar preferencias de cookies": "Update cookie preferences",
    "© 2026 Pachedev. Todos los derechos reservados.":
        "© 2026 Pachedev. All rights reserved.",
    "Hecho con": "Made with",
    "y código": "and code",
    # ── Sobre mí ──────────────────────────────────────────────────────────
    "Hola, soy Gerardo Pacheco": "Hi, I'm Gerardo Pacheco",
    "Ingeniero en Sistemas Computacionales con más de 8 años de experiencia diseñando y desarrollando soluciones de software que impulsan la eficiencia y el crecimiento de las empresas.":
        "Computer Systems Engineer with over 8 years of experience designing and building software solutions that drive efficiency and growth for companies.",
    "Me especializo en Odoo, Python, automatización de procesos y arquitecturas en la nube. Me apasiona resolver problemas complejos y convertir ideas en soluciones tecnológicas reales que generan impacto.":
        "I specialize in Odoo, Python, process automation and cloud architectures. I'm passionate about solving complex problems and turning ideas into real, impactful technology solutions.",
    "Enfocado en soluciones reales": "Focused on real solutions",
    "Trabajo en equipo y liderazgo": "Teamwork and leadership",
    "Código limpio y escalable": "Clean, scalable code",
    "Mejora continua e innovación": "Continuous improvement and innovation",
    "Qué me define": "What defines me",
    "Pasión por la tecnología, compromiso con los resultados":
        "Passion for technology, commitment to results",
    "Creo en el poder de la tecnología para transformar negocios. Mi enfoque combina conocimiento técnico, pensamiento estratégico y metodologías ágiles para entregar soluciones de alto valor.":
        "I believe in the power of technology to transform businesses. My approach combines technical expertise, strategic thinking and agile methodologies to deliver high-value solutions.",
    "Pensamiento analítico y resolución de problemas complejos":
        "Analytical thinking and complex problem solving",
    "Comunicación clara y trabajo colaborativo": "Clear communication and collaboration",
    "Metodologías ágiles y gestión de proyectos": "Agile methodologies and project management",
    "Orientación a resultados y mejora continua": "Results orientation and continuous improvement",
    "reducción promedio en tiempos de procesos": "average reduction in process times",
    "reducción de costos operativos lograda": "reduction in operating costs achieved",
    "empresas transformadas con automatización (RPA)": "companies transformed with automation (RPA)",
    "reportes generados en sistemas implementados": "reports generated in implemented systems",
    "Habilidades": "Skills",
    "Tecnologías con las que construyo soluciones": "Technologies I build solutions with",
    "Desarrollo Backend (Python, Django, Odoo)": "Backend Development (Python, Django, Odoo)",
    "Automatización (RPA, UiPath, Python)": "Automation (RPA, UiPath, Python)",
    "Desarrollo Frontend (Angular, JS, Ionic, Flutter)": "Frontend Development (Angular, JS, Ionic, Flutter)",
    "Bases de Datos (PostgreSQL, MySQL)": "Databases (PostgreSQL, MySQL)",
    "Lenguajes &amp; Frameworks": "Languages & Frameworks",
    "Herramientas &amp; Otros": "Tools & Others",
    "Mi experiencia": "My experience",
    "Trayectoria profesional": "Professional background",
    "Dic 2023 – Actualidad": "Dec 2023 – Present",
    "Lidero equipos técnicos y proyectos de automatización e integración. Diseño soluciones RPA con UiPath, ElectroNeek y Robocorp. Planifico arquitecturas y estrategias tecnológicas que optimizan procesos y generan impacto medible en las empresas.":
        "I lead technical teams and automation and integration projects. I design RPA solutions with UiPath, ElectroNeek and Robocorp, and plan technology architectures and strategies that optimize processes and deliver measurable business impact.",
    "Jul 2021 – Nov 2023": "Jul 2021 – Nov 2023",
    "Desarrollador Full-Stack": "Full-Stack Developer",
    "Desarrollo de aplicaciones web, APIs y automatización de procesos. Implementación de chatbots con Python e Infobip. Administración de arquitecturas en la nube y bases de datos.":
        "Development of web applications, APIs and process automation. Chatbot implementation with Python and Infobip. Management of cloud architectures and databases.",
    "Mar 2018 – Jun 2021": "Mar 2018 – Jun 2021",
    "Desarrollador de Software": "Software Developer",
    "Desarrollo y mantenimiento de sistemas con Odoo, Django y tecnologías web. Automatización de pruebas con Robot Framework. Participación en proyectos de alto impacto para sector público y privado.":
        "Development and maintenance of systems with Odoo, Django and web technologies. Test automation with Robot Framework. Participation in high-impact projects for the public and private sectors.",
    "Educación": "Education",
    "Ingeniería en Sistemas Computacionales": "Computer Systems Engineering",
    "Diplomado en Liderazgo y Gestión Agile para el Desarrollo de Software":
        "Diploma in Agile Leadership and Management for Software Development",
    "Certificaciones": "Certifications",
    # ── Legales ───────────────────────────────────────────────────────────
    "Legal": "Legal",
    "Pachedev, representado por Gerardo Pacheco, con sitio web pachedev.com, es responsable del tratamiento de los datos personales que nos proporciones, conforme a la Ley Federal de Protección de Datos Personales en Posesión de los Particulares.":
        "Pachedev, represented by Gerardo Pacheco, with website pachedev.com, is responsible for processing the personal data you provide, in accordance with applicable data protection law.",
    "Datos que recabamos": "Data we collect",
    "A través del formulario de contacto recabamos: nombre, correo electrónico, empresa (opcional) y la información que decidas compartir en tu mensaje.":
        "Through the contact form we collect: name, email, company (optional) and the information you choose to share in your message.",
    "Finalidades del tratamiento": "Purposes of processing",
    "Responder a tus solicitudes de información o cotización.":
        "Respond to your requests for information or quotes.",
    "Dar seguimiento a propuestas de servicios.": "Follow up on service proposals.",
    "Enviarte información relacionada con tu solicitud.":
        "Send you information related to your request.",
    "Protección y conservación": "Protection and retention",
    "Tus datos se almacenan en sistemas protegidos con acceso restringido y no se venden ni comparten con terceros, salvo obligación legal.":
        "Your data is stored in protected systems with restricted access and is neither sold nor shared with third parties, except where legally required.",
    "Derechos ARCO": "Your data rights",
    "Puedes ejercer tus derechos de Acceso, Rectificación, Cancelación u Oposición escribiendo a":
        "You can exercise your rights of Access, Rectification, Cancellation or Objection by writing to",
    "Cambios al aviso": "Changes to this notice",
    "Cualquier modificación a este aviso se publicará en esta misma página.":
        "Any changes to this notice will be published on this same page.",
    "Última actualización: julio 2026.": "Last updated: July 2026.",
    "El uso de este sitio web implica la aceptación de los presentes términos y condiciones.":
        "Using this website implies acceptance of these terms and conditions.",
    "Uso del sitio": "Use of the site",
    "El contenido de este sitio tiene fines informativos y de difusión profesional. Queda prohibido su uso con fines ilícitos o que afecten la operación del sitio.":
        "The content of this site is for informational and professional purposes. Any unlawful use, or use that harms the site's operation, is prohibited.",
    "Propiedad intelectual": "Intellectual property",
    "Los textos, artículos del blog, código de ejemplo, imágenes y la marca Pachedev son propiedad de Gerardo Pacheco, salvo que se indique lo contrario. El contenido del blog puede citarse con atribución y enlace a la fuente.":
        "The texts, blog articles, sample code, images and the Pachedev brand are the property of Gerardo Pacheco, unless otherwise stated. Blog content may be quoted with attribution and a link to the source.",
    "Servicios": "Services",
    "La información de servicios publicada no constituye una oferta vinculante. Los alcances, tiempos y costos de cada proyecto se acuerdan por escrito en propuestas individuales.":
        "The published service information does not constitute a binding offer. The scope, timeline and cost of each project are agreed in writing in individual proposals.",
    "Responsabilidad": "Liability",
    "No nos hacemos responsables por el uso que terceros den a la información publicada, ni por interrupciones temporales del servicio del sitio.":
        "We are not liable for third-party use of the published information, nor for temporary interruptions of the site's service.",
    "Este sitio utiliza cookies para su funcionamiento y para medir de forma anónima el uso del contenido.":
        "This site uses cookies for its operation and to anonymously measure content usage.",
    "Cookies esenciales": "Essential cookies",
    "Necesarias para la operación del sitio (sesión, idioma, seguridad). No pueden desactivarse.":
        "Required for the site to work (session, language, security). They cannot be disabled.",
    "Cookies de analítica": "Analytics cookies",
    "Utilizamos herramientas de medición (Google Tag Manager) para entender qué contenido es más útil. No usamos cookies publicitarias ni de rastreo de terceros con fines comerciales.":
        "We use measurement tools (Google Tag Manager) to understand which content is most useful. We do not use advertising or third-party tracking cookies for commercial purposes.",
    "Gestión de cookies": "Managing cookies",
    "Puedes eliminar o bloquear las cookies desde la configuración de tu navegador en cualquier momento.":
        "You can delete or block cookies from your browser settings at any time.",
    # ── Servicios (listado /servicios y detalle) ──────────────────────────
    # Título partido: "impulsan tu negocio" va en <span text-o-color-2> (como en
    # el home), por eso son dos términos model_terms independientes.
    "Soluciones tecnológicas que": "Technology solutions that",
    "impulsan tu negocio": "drive your business",
    "Ayudo a empresas a optimizar procesos, automatizar operaciones y construir software a la medida con tecnologías modernas y metodologías ágiles.":
        "I help companies optimize processes, automate operations and build custom software with modern technologies and agile methodologies.",
    "Nuestros servicios": "Our services",
    "¿En qué puedo ayudarte?": "How can I help you?",
    "Más información": "Learn more",
    "Nuestro proceso": "Our process",
    "Así trabajamos contigo": "How we work with you",
    "Volver a servicios": "Back to services",
    "Servicio": "Service",
    "Agendar una reunión": "Schedule a meeting",
    "Solicitar cotización": "Request a quote",
    "¿Qué es?": "What is it?",
    "Nuestra propuesta de valor": "Our value proposition",
    "Enfoque": "Approach",
    "Problemas que resolvemos": "Problems we solve",
    "¿Qué problemas resolvemos?": "What problems do we solve?",
    "Beneficios clave": "Key benefits",
    "Beneficios para tu empresa": "Benefits for your business",
    "¿Para quién es este servicio?": "Who is this service for?",
    "Cliente ideal": "Ideal client",
    "Alcance del servicio": "Service scope",
    "Características principales": "Key features",
    "Tecnologías y herramientas": "Technologies and tools",
    "Nuestro proceso de trabajo": "Our workflow",
    "Entregables incluidos": "Included deliverables",
    "Casos de uso": "Use cases",
    "Metodologías": "Methodologies",
    "Preguntas frecuentes": "Frequently asked questions",
    "¿Listo para transformar tu negocio?": "Ready to transform your business?",
    "Hablemos sobre tu proyecto y descubramos cómo podemos ayudarte a alcanzar tus objetivos.":
        "Let's talk about your project and find out how I can help you reach your goals.",
    "Agendar reunión": "Schedule a meeting",
    # Pasos del proceso (detalle servicio/proyecto)
    "Entendemos tu negocio": "We understand your business",
    "Escuchamos tus necesidades y analizamos tus procesos para entender el problema real.":
        "We listen to your needs and analyze your processes to understand the real problem.",
    "Proponemos la solución": "We propose the solution",
    "Diseñamos la mejor estrategia tecnológica alineada a tus objetivos.":
        "We design the best technology strategy aligned with your goals.",
    "Desarrollamos": "We build",
    "Construimos la solución con buenas prácticas, calidad y seguridad.":
        "We build the solution with best practices, quality and security.",
    "Implementamos": "We deploy",
    "Desplegamos, integramos y capacitamos a tu equipo para el uso.":
        "We deploy, integrate and train your team to use it.",
    "Optimizamos y escalamos": "We optimize and scale",
    "Monitoreamos resultados y mejoramos continuamente para escalar tu negocio.":
        "We monitor results and continuously improve to scale your business.",
    # ── Portfolio (listado y detalle) ─────────────────────────────────────
    "Ver caso de éxito": "View case study",
    "Portafolio": "Portfolio",
    "Proyectos que generan": "Projects that create",
    "impacto": "impact",
    "Soluciones tecnológicas reales que han ayudado a empresas a optimizar procesos, automatizar tareas y crecer.":
        "Real technology solutions that have helped companies optimize processes, automate tasks and grow.",
    "Todos": "All",
    "Aún no hay proyectos en esta categoría.": "No projects in this category yet.",
    "Volver al portafolio": "Back to portfolio",
    "Cliente": "Client",
    "Industria": "Industry",
    "Tecnologías": "Technologies",
    "Rol": "Role",
    "Duración": "Duration",
    "Año": "Year",
    "Sitio web": "Website",
    "Problema / Objetivo": "Problem / Objective",
    "Solución implementada": "Implemented solution",
    "Galería del proyecto": "Project gallery",
    "Resultados e impacto": "Results & impact",
    "Retos y aprendizajes": "Challenges & learnings",
    "Proyectos relacionados": "Related projects",
    # ── Contacto ──────────────────────────────────────────────────────────
    "Cuéntame qué necesitas y te responderé lo antes posible.":
        "Tell me what you need and I'll get back to you as soon as possible.",
    "Nombre *": "Name *",
    "Correo electrónico *": "Email *",
    "Empresa": "Company",
    "Servicio de interés": "Service of interest",
    "— Selecciona una opción —": "— Select an option —",
    "Mensaje *": "Message *",
    "He leído y acepto el": "I have read and accept the",
    "aviso de privacidad": "privacy policy",
    "y autorizo el uso de mis datos para dar seguimiento a mi solicitud. *":
        "and authorize the use of my data to follow up on my request. *",
    "Enviar mensaje": "Send message",
    "Correo": "Email",
    "Ubicación": "Location",
    "Ciudad de México, México · Trabajo remoto con todo el mundo":
        "Mexico City, Mexico · Remote work worldwide",
    "Redes": "Social",
    "¡Gracias por tu mensaje!": "Thanks for your message!",
    "He recibido tu solicitud y te responderé lo antes posible, normalmente en menos de 24 horas hábiles.":
        "I've received your request and will reply as soon as possible, usually within 24 business hours.",
    "Volver al inicio": "Back to home",
    "Visitar el blog": "Visit the blog",
    # ── Blog ──────────────────────────────────────────────────────────────
    "Ideas, experiencias y conocimiento": "Ideas, experiences and knowledge",
    "min de lectura": "min read",
    "Volver al blog": "Back to blog",
    "Artículos populares": "Popular articles",
    "Ideas, experiencias y conocimiento sobre Odoo, desarrollo de software, automatización, cloud y buenas prácticas.":
        "Ideas, experiences and knowledge about Odoo, software development, automation, cloud and best practices.",
}
