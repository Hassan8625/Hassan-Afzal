document.addEventListener('DOMContentLoaded', () => {
    // Mobile Navigation Toggle
    const menuToggle = document.getElementById('menuToggle');
    const navLinks = document.getElementById('navLinks');

    if (menuToggle && navLinks) {
        menuToggle.addEventListener('click', () => {
            navLinks.classList.toggle('open');
            const icon = menuToggle.querySelector('i');
            if (icon) {
                if (navLinks.classList.contains('open')) {
                    icon.classList.remove('fa-bars');
                    icon.classList.add('fa-times');
                } else {
                    icon.classList.remove('fa-times');
                    icon.classList.add('fa-bars');
                }
            }
        });

        // Close menu on link click
        navLinks.querySelectorAll('a').forEach(link => {
            link.addEventListener('click', () => {
                navLinks.classList.remove('open');
                const icon = menuToggle.querySelector('i');
                if (icon) {
                    icon.classList.remove('fa-times');
                    icon.classList.add('fa-bars');
                }
            });
        });
    }

    // Scroll Active Section Link Highlighting
    const sections = document.querySelectorAll('section');
    const navItems = document.querySelectorAll('nav ul li a');

    window.addEventListener('scroll', () => {
        let current = '';
        sections.forEach(section => {
            const sectionTop = section.offsetTop;
            const sectionHeight = section.clientHeight;
            if (pageYOffset >= (sectionTop - 200)) {
                current = section.getAttribute('id');
            }
        });

        navItems.forEach(item => {
            item.classList.remove('active');
            if (item.getAttribute('href') === `#${current}`) {
                item.classList.add('active');
            }
        });
    });

    // Skill Bar Animation on Intersection
    const skillBars = document.querySelectorAll('.skill-bar-fill');
    const skillObserverOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };

    const skillObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const bar = entry.target;
                const value = bar.getAttribute('data-value');
                bar.style.width = `${value}%`;
                observer.unobserve(bar);
            }
        });
    }, skillObserverOptions);

    skillBars.forEach(bar => {
        skillObserver.observe(bar);
    });

    // General Scroll Entrance Animations
    const animatedElements = document.querySelectorAll('.glass-card, .timeline-item, .skills-category, .section-header');
    
    // Set initial opacity and transform in JS to avoid flashing on load
    animatedElements.forEach(el => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(20px)';
        el.style.transition = 'opacity 0.6s ease-out, transform 0.6s ease-out';
    });

    const generalObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const el = entry.target;
                el.style.opacity = '1';
                el.style.transform = 'translateY(0)';
                observer.unobserve(el);
            }
        });
    }, {
        threshold: 0.05,
        rootMargin: '0px 0px -30px 0px'
    });

    animatedElements.forEach(el => {
        generalObserver.observe(el);
    });

    // Interactive Mouse Glow Effect
    const glowOrb = document.createElement('div');
    glowOrb.style.position = 'fixed';
    glowOrb.style.width = '300px';
    glowOrb.style.height = '300px';
    glowOrb.style.borderRadius = '50%';
    glowOrb.style.background = 'radial-gradient(circle, rgba(16, 185, 129, 0.10) 0%, rgba(59, 130, 246, 0.04) 50%, transparent 100%)';
    glowOrb.style.pointerEvents = 'none';
    glowOrb.style.zIndex = '-2';
    glowOrb.style.transform = 'translate(-50%, -50%)';
    glowOrb.style.transition = 'top 0.1s ease-out, left 0.1s ease-out';
    document.body.appendChild(glowOrb);

    document.addEventListener('mousemove', (e) => {
        glowOrb.style.left = `${e.clientX}px`;
        glowOrb.style.top = `${e.clientY}px`;
    });


    // ==========================================================================
    // REAL-TIME DEVELOPER EDITOR LOGIC (VIEW TO MODEL / MODEL TO VIEW)
    // ==========================================================================

    const editModeToggle = document.getElementById('editModeToggle');
    const editBanner = document.getElementById('editBanner');
    const editableTexts = document.querySelectorAll('.editable');

    // 1. Initial Edit Mode state comes from the server-side session (rendered into
    // window.isAdminAuthenticated in base.html) — that's what the API actually checks,
    // so the UI shouldn't trust anything client-side for this.
    const isEditMode = window.isAdminAuthenticated === true;
    if (editModeToggle) {
        editModeToggle.checked = isEditMode;
        toggleEditingState(isEditMode);

        editModeToggle.addEventListener('change', (e) => {
            const active = e.target.checked;
            if (active) {
                // Keep the toggle visually unchecked until unlocked
                editModeToggle.checked = false;
                openModal('passwordModal');
            } else {
                editModeToggle.checked = false;
                toggleEditingState(false);
                window.isAdminAuthenticated = false;
                fetch('/api/auth/logout/', {
                    method: 'POST',
                    headers: { 'X-CSRFToken': window.csrfToken }
                }).catch(() => {});
            }
        });
    }

    function toggleEditingState(active) {
        if (active) {
            document.body.classList.add('editing-active');
            editableTexts.forEach(el => {
                el.setAttribute('contenteditable', 'true');
            });
        } else {
            document.body.classList.remove('editing-active');
            editableTexts.forEach(el => {
                el.setAttribute('contenteditable', 'false');
                window.getSelection().removeAllRanges(); // clear selection if any
            });
        }
    }

    // 2. Auto-save inline edits when contenteditable elements lose focus (blur)
    editableTexts.forEach(el => {
        let originalText = '';

        el.addEventListener('focus', (e) => {
            originalText = e.target.innerText.trim();
        });

        el.addEventListener('blur', async (e) => {
            const currentText = e.target.innerText.trim();
            if (currentText === originalText) return; // no change, do nothing

            const model = el.getAttribute('data-model');
            const field = el.getAttribute('data-field');

            if (!model || !field) return;

            // Prepare saving state UI
            el.classList.add('editable-saving');

            // Send dynamic view-to-model save request
            try {
                const response = await fetch('/api/bio/update/', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': window.csrfToken
                    },
                    body: JSON.stringify({ [field]: currentText })
                });

                const result = await response.json();
                el.classList.remove('editable-saving');

                if (response.ok && result.status === 'success') {
                    // Success micro-animation feedback
                    el.classList.add('editable-success-pulse');
                    setTimeout(() => el.classList.remove('editable-success-pulse'), 1000);
                    
                    // Update originalText cache to new state
                    originalText = currentText;
                } else {
                    // Revert on validation error
                    el.innerText = originalText;
                    alert(`Save failed: ${JSON.stringify(result.errors || result.message)}`);
                }
            } catch (err) {
                el.classList.remove('editable-saving');
                el.innerText = originalText;
                alert(`Error connecting to server: ${err.message}`);
            }
        });

        // Intercept enter key for single-line inputs to blur and save instead of newline
        el.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !el.classList.contains('hero-desc')) {
                e.preventDefault();
                el.blur();
            }
        });
    });

    // 3. Profile picture live file upload handler
    const bioPicInput = document.getElementById('bioPicInput');
    const bioProfilePic = document.getElementById('bioProfilePic');

    if (bioPicInput && bioProfilePic) {
        bioPicInput.addEventListener('change', async (e) => {
            const file = e.target.files[0];
            if (!file) return;

            const formData = new FormData();
            formData.append('profile_picture', file);

            // Set saving state overlay
            const imgWrapper = bioProfilePic.parentElement;
            imgWrapper.classList.add('editable-saving');

            try {
                const response = await fetch('/api/bio/update/', {
                    method: 'POST',
                    headers: {
                        'X-CSRFToken': window.csrfToken
                    },
                    body: formData
                });

                const result = await response.json();
                imgWrapper.classList.remove('editable-saving');

                if (response.ok && result.status === 'success') {
                    bioProfilePic.src = result.data.profile_picture;
                    // Success pulse
                    imgWrapper.classList.add('editable-success-pulse');
                    setTimeout(() => imgWrapper.classList.remove('editable-success-pulse'), 1000);
                } else {
                    alert(`Profile picture upload failed: ${JSON.stringify(result.errors || result.message)}`);
                }
            } catch (err) {
                imgWrapper.classList.remove('editable-saving');
                alert(`Error uploading file: ${err.message}`);
            }
        });
    }
});


// ==============================================================================
// MODAL FORMS HANDLERS & CRUD OPERATIONS (VIEW TO MODEL / MODEL TO VIEW)
// ==============================================================================

// ------------------------------------------------------------------------------
// PASSWORD PROTECTION MODAL
// ------------------------------------------------------------------------------

// Confirmation Modal State Helper
let currentDeleteCallback = null;

function openConfirmDeleteModal(message, confirmCallback) {
    const modal = document.getElementById('confirmDeleteModal');
    const messageEl = document.getElementById('confirmDeleteMessage');
    if (modal && messageEl) {
        messageEl.textContent = message;
        currentDeleteCallback = confirmCallback;
        modal.classList.add('open');
    }
}

function closeConfirmDeleteModal() {
    const modal = document.getElementById('confirmDeleteModal');
    if (modal) {
        modal.classList.remove('open');
        currentDeleteCallback = null;
    }
}

function submitConfirmDelete() {
    if (currentDeleteCallback) {
        currentDeleteCallback();
    }
    closeConfirmDeleteModal();
}

function closePasswordModal() {
    closeModal('passwordModal');
    const toggle = document.getElementById('editModeToggle');
    if (toggle) toggle.checked = false;
    const errorEl = document.getElementById('passwordError');
    if (errorEl) {
        errorEl.textContent = '';
        errorEl.classList.remove('visible');
    }
}

async function submitPasswordForm(event) {
    event.preventDefault();
    const input = document.getElementById('developer_password');
    const errorEl = document.getElementById('passwordError');
    const toggle = document.getElementById('editModeToggle');
    const submitBtn = event.target.querySelector('button[type="submit"]');

    if (errorEl) {
        errorEl.textContent = '';
        errorEl.classList.remove('visible');
    }
    if (submitBtn) submitBtn.disabled = true;

    try {
        // The password is verified server-side against the site's admin account —
        // this just establishes a real Django session, it's not the actual gate.
        const response = await fetch('/api/auth/login/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': window.csrfToken
            },
            body: JSON.stringify({ password: input.value })
        });
        const result = await response.json();

        if (response.ok && result.status === 'success') {
            window.isAdminAuthenticated = true;
            // Django rotates the CSRF token on login — adopt the new one or every
            // save after this point would 403.
            if (result.csrf_token) window.csrfToken = result.csrf_token;
            document.body.classList.add('editing-active');
            document.querySelectorAll('.editable').forEach(el => {
                el.setAttribute('contenteditable', 'true');
            });

            if (toggle) toggle.checked = true;
            input.value = '';
            input.classList.remove('invalid');
            closeModal('passwordModal');
        } else {
            if (errorEl) {
                errorEl.textContent = result.message || 'Incorrect password! Access denied.';
                errorEl.classList.add('visible');
            }
            input.classList.add('invalid');
            input.value = '';
            input.focus();
        }
    } catch (err) {
        if (errorEl) {
            errorEl.textContent = `Error connecting to server: ${err.message}`;
            errorEl.classList.add('visible');
        }
    } finally {
        if (submitBtn) submitBtn.disabled = false;
    }
}

// Close modal when clicking escape key or clicking backdrop
window.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        const openModal = document.querySelector('.modal.open');
        if (openModal) {
            if (openModal.id === 'passwordModal') {
                closePasswordModal();
            } else if (openModal.id === 'confirmDeleteModal') {
                closeConfirmDeleteModal();
            } else {
                closeModal(openModal.id);
            }
        }
    }
});

// Helper function to show errors under input fields from Django forms validation JSON
function showFormValidationErrors(formId, errors) {
    // Clear previous errors
    clearFormErrors(formId);
    
    // Add new errors
    for (const field in errors) {
        const errorMsgContainer = document.getElementById(`error_${formId.replace('Form', '')}_${field}`);
        const inputControl = document.getElementById(`${formId.replace('Form', '')}_${field}`);
        
        if (errorMsgContainer) {
            // Get error message string
            const errorMsg = errors[field].map(err => err.message).join(', ');
            errorMsgContainer.textContent = errorMsg;
            errorMsgContainer.classList.add('visible');
        }
        
        if (inputControl) {
            inputControl.classList.add('invalid');
        }
    }
}

function clearFormErrors(formId) {
    const errorContainers = document.querySelectorAll(`#${formId} .error-msg`);
    errorContainers.forEach(container => {
        container.textContent = '';
        container.classList.remove('visible');
    });

    const inputControls = document.querySelectorAll(`#${formId} .form-control`);
    inputControls.forEach(control => {
        control.classList.remove('invalid');
    });
}

// Shows Django form validation errors inline when present, otherwise falls back
// to a plain alert — handles the {message} shape returned by a 403 (e.g. the
// admin session expired mid-edit) instead of crashing on a missing .errors key.
function handleApiError(formId, result) {
    if (result && result.errors) {
        showFormValidationErrors(formId, result.errors);
    } else {
        alert((result && result.message) || 'Request failed.');
    }
}

function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.remove('open');
        const form = modal.querySelector('form');
        if (form) {
            form.reset();
            clearFormErrors(form.id);
        }
    }
}

function openModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.add('open');
        // focus first input
        const firstInput = modal.querySelector('input:not([type="hidden"]), select, textarea');
        if (firstInput) firstInput.focus();
    }
}


// ------------------------------------------------------------------------------
// EDUCATION CRUD
// ------------------------------------------------------------------------------

function openEducationModal(id = null) {
    const form = document.getElementById('educationForm');
    const title = document.getElementById('educationModalTitle');
    
    form.reset();
    clearFormErrors('educationForm');
    
    if (id) {
        // Edit Mode: Retrieve data from elements in the card attributes
        const card = document.getElementById(`education-${id}`);
        if (!card) return;
        
        document.getElementById('edu_id').value = id;
        document.getElementById('edu_degree').value = card.getAttribute('data-degree');
        document.getElementById('edu_institution').value = card.getAttribute('data-institution');
        document.getElementById('edu_start_date').value = card.getAttribute('data-start_date');
        document.getElementById('edu_end_date').value = card.getAttribute('data-end_date');
        document.getElementById('edu_description').value = card.getAttribute('data-description');
        document.getElementById('edu_order').value = card.getAttribute('data-order');
        
        title.textContent = 'Edit Education';
    } else {
        // Create Mode
        document.getElementById('edu_id').value = '';
        title.textContent = 'Add Education';
    }
    
    openModal('educationModal');
}

async function saveEducation(event) {
    event.preventDefault();
    const form = document.getElementById('educationForm');
    const formData = new FormData(form);
    const id = document.getElementById('edu_id').value;
    
    const url = id ? `/api/education/${id}/` : '/api/education/';
    
    try {
        const response = await fetch(url, {
            method: 'POST',
            headers: {
                'X-CSRFToken': window.csrfToken
            },
            body: formData
        });
        
        const result = await response.json();
        
        if (response.ok && result.status === 'success') {
            closeModal('educationModal');
            // Refresh/Add the item in the DOM dynamically
            updateEducationDOM(result.data, !!id);
        } else {
            handleApiError('educationForm', result);
        }
    } catch (err) {
        alert(`Error saving education: ${err.message}`);
    }
}

function deleteEducation(id) {
    openConfirmDeleteModal('Are you sure you want to delete this education entry?', async () => {
        try {
            const response = await fetch(`/api/education/${id}/`, {
                method: 'DELETE',
                headers: {
                    'X-CSRFToken': window.csrfToken
                }
            });
            
            const result = await response.json();
            
            if (response.ok && result.status === 'success') {
                const card = document.getElementById(`education-${id}`);
                if (card) {
                    card.remove();
                }
                
                // Check if timeline is empty
                const container = document.getElementById('education-timeline-container');
                if (container && container.querySelectorAll('.timeline-item').length === 0) {
                    container.innerHTML = '<p id="education-empty-msg" style="text-align: center; color: var(--text-secondary);">No education history available.</p>';
                }
            } else {
                alert(`Delete failed: ${result.message}`);
            }
        } catch (err) {
            alert(`Error deleting: ${err.message}`);
        }
    });
}

function updateEducationDOM(data, isUpdate) {
    const container = document.getElementById('education-timeline-container');
    const emptyMsg = document.getElementById('education-empty-msg');
    if (emptyMsg) emptyMsg.remove();
    
    const cardHTML = `
        <div class="timeline-dot"></div>
        <div class="glass-card">
            <div class="card-edit-actions admin-only">
                <button class="btn-card-edit" onclick="openEducationModal(${data.id})"><i class="fa-solid fa-pencil"></i></button>
                <button class="btn-card-delete" onclick="deleteEducation(${data.id})"><i class="fa-solid fa-trash"></i></button>
            </div>
            <div class="timeline-header">
                <div>
                    <h3 class="timeline-title">${data.degree}</h3>
                    <span class="timeline-subtitle">${data.institution}</span>
                </div>
                <span class="timeline-date">${data.start_date} - ${data.end_date}</span>
            </div>
            <p class="timeline-desc" ${data.description ? '' : 'style="display: none;"'}>${data.description}</p>
        </div>
    `;
    
    if (isUpdate) {
        const card = document.getElementById(`education-${data.id}`);
        if (card) {
            card.innerHTML = cardHTML;
            // update data attributes
            card.setAttribute('data-degree', data.degree);
            card.setAttribute('data-institution', data.institution);
            card.setAttribute('data-start_date', data.start_date);
            card.setAttribute('data-end_date', data.end_date);
            card.setAttribute('data-description', data.description);
            card.setAttribute('data-order', data.order);
        }
    } else {
        const item = document.createElement('div');
        item.className = 'timeline-item';
        item.id = `education-${data.id}`;
        item.setAttribute('data-id', data.id);
        item.setAttribute('data-degree', data.degree);
        item.setAttribute('data-institution', data.institution);
        item.setAttribute('data-start_date', data.start_date);
        item.setAttribute('data-end_date', data.end_date);
        item.setAttribute('data-description', data.description);
        item.setAttribute('data-order', data.order);
        item.innerHTML = cardHTML;
        
        container.appendChild(item);
    }
}


// ------------------------------------------------------------------------------
// EXPERIENCE CRUD
// ------------------------------------------------------------------------------

function openExperienceModal(id = null) {
    const form = document.getElementById('experienceForm');
    const title = document.getElementById('experienceModalTitle');
    
    form.reset();
    clearFormErrors('experienceForm');
    
    if (id) {
        const card = document.getElementById(`experience-${id}`);
        if (!card) return;
        
        document.getElementById('exp_id').value = id;
        document.getElementById('exp_job_title').value = card.getAttribute('data-job_title');
        document.getElementById('exp_company').value = card.getAttribute('data-company');
        document.getElementById('exp_location').value = card.getAttribute('data-location');
        document.getElementById('exp_start_date').value = card.getAttribute('data-start_date');
        document.getElementById('exp_end_date').value = card.getAttribute('data-end_date');
        document.getElementById('exp_description').value = card.getAttribute('data-description');
        document.getElementById('exp_is_current').checked = card.getAttribute('data-is_current') === 'true';
        document.getElementById('exp_order').value = card.getAttribute('data-order');
        
        title.textContent = 'Edit Experience';
    } else {
        document.getElementById('exp_id').value = '';
        title.textContent = 'Add Experience';
    }
    
    openModal('experienceModal');
}

async function saveExperience(event) {
    event.preventDefault();
    const form = document.getElementById('experienceForm');
    const formData = new FormData(form);
    const id = document.getElementById('exp_id').value;
    
    const url = id ? `/api/experience/${id}/` : '/api/experience/';
    
    try {
        const response = await fetch(url, {
            method: 'POST',
            headers: {
                'X-CSRFToken': window.csrfToken
            },
            body: formData
        });
        
        const result = await response.json();
        
        if (response.ok && result.status === 'success') {
            closeModal('experienceModal');
            updateExperienceDOM(result.data, !!id);
        } else {
            handleApiError('experienceForm', result);
        }
    } catch (err) {
        alert(`Error saving experience: ${err.message}`);
    }
}

function deleteExperience(id) {
    openConfirmDeleteModal('Are you sure you want to delete this experience entry?', async () => {
        try {
            const response = await fetch(`/api/experience/${id}/`, {
                method: 'DELETE',
                headers: {
                    'X-CSRFToken': window.csrfToken
                }
            });
            
            const result = await response.json();
            
            if (response.ok && result.status === 'success') {
                const card = document.getElementById(`experience-${id}`);
                if (card) card.remove();
            } else {
                alert(`Delete failed: ${result.message}`);
            }
        } catch (err) {
            alert(`Error deleting: ${err.message}`);
        }
    });
}

function updateExperienceDOM(data, isUpdate) {
    const container = document.getElementById('experience-timeline-container');
    
    const locationStr = data.location ? ` (${data.location})` : '';
    const cardHTML = `
        <div class="timeline-dot"></div>
        <div class="glass-card">
            <div class="card-edit-actions admin-only">
                <button class="btn-card-edit" onclick="openExperienceModal(${data.id})"><i class="fa-solid fa-pencil"></i></button>
                <button class="btn-card-delete" onclick="deleteExperience(${data.id})"><i class="fa-solid fa-trash"></i></button>
            </div>
            <div class="timeline-header">
                <div>
                    <h3 class="timeline-title">${data.job_title}</h3>
                    <span class="timeline-subtitle">${data.company}${locationStr}</span>
                </div>
                <span class="timeline-date">${data.start_date} - ${data.end_date}</span>
            </div>
            <p class="timeline-desc" ${data.description ? '' : 'style="display: none;"'}>${data.description}</p>
        </div>
    `;
    
    if (isUpdate) {
        const card = document.getElementById(`experience-${data.id}`);
        if (card) {
            card.innerHTML = cardHTML;
            card.setAttribute('data-job_title', data.job_title);
            card.setAttribute('data-company', data.company);
            card.setAttribute('data-location', data.location);
            card.setAttribute('data-start_date', data.start_date);
            card.setAttribute('data-end_date', data.end_date);
            card.setAttribute('data-description', data.description);
            card.setAttribute('data-is_current', data.is_current ? 'true' : 'false');
            card.setAttribute('data-order', data.order);
        }
    } else {
        const item = document.createElement('div');
        item.className = 'timeline-item';
        item.id = `experience-${data.id}`;
        item.setAttribute('data-id', data.id);
        item.setAttribute('data-job_title', data.job_title);
        item.setAttribute('data-company', data.company);
        item.setAttribute('data-location', data.location);
        item.setAttribute('data-start_date', data.start_date);
        item.setAttribute('data-end_date', data.end_date);
        item.setAttribute('data-description', data.description);
        item.setAttribute('data-is_current', data.is_current ? 'true' : 'false');
        item.setAttribute('data-order', data.order);
        item.innerHTML = cardHTML;
        
        container.appendChild(item);
    }
}


// ------------------------------------------------------------------------------
// SKILLS CRUD
// ------------------------------------------------------------------------------

function openSkillModal(id = null) {
    const form = document.getElementById('skillForm');
    const title = document.getElementById('skillModalTitle');
    
    form.reset();
    clearFormErrors('skillForm');
    
    // reset range text label
    const rangeInput = document.getElementById('skill_proficiency');
    rangeInput.value = 80;
    rangeInput.nextElementSibling.value = '80%';
    
    if (id) {
        const item = document.getElementById(`skill-${id}`);
        if (!item) return;
        
        document.getElementById('skill_id').value = id;
        document.getElementById('skill_name').value = item.getAttribute('data-name');
        document.getElementById('skill_category').value = item.getAttribute('data-category');
        
        const proficiency = item.getAttribute('data-proficiency');
        rangeInput.value = proficiency;
        rangeInput.nextElementSibling.value = proficiency + '%';
        
        document.getElementById('skill_icon').value = item.getAttribute('data-icon');
        
        title.textContent = 'Edit Skill';
    } else {
        document.getElementById('skill_id').value = '';
        title.textContent = 'Add Skill';
    }
    
    openModal('skillModal');
}

async function saveSkill(event) {
    event.preventDefault();
    const form = document.getElementById('skillForm');
    const formData = new FormData(form);
    const id = document.getElementById('skill_id').value;
    
    const url = id ? `/api/skills/${id}/` : '/api/skills/';
    
    try {
        const response = await fetch(url, {
            method: 'POST',
            headers: {
                'X-CSRFToken': window.csrfToken
            },
            body: formData
        });
        
        const result = await response.json();
        
        if (response.ok && result.status === 'success') {
            closeModal('skillModal');
            // Re-render skills (refresh section dynamically or rebuild DOM)
            // Rebuilding/refreshing is cleanest or updating inline
            updateSkillDOM(result.data, !!id);
        } else {
            handleApiError('skillForm', result);
        }
    } catch (err) {
        alert(`Error saving skill: ${err.message}`);
    }
}

function deleteSkill(id) {
    openConfirmDeleteModal('Are you sure you want to delete this skill?', async () => {
        try {
            const response = await fetch(`/api/skills/${id}/`, {
                method: 'DELETE',
                headers: {
                    'X-CSRFToken': window.csrfToken
                }
            });
            
            const result = await response.json();
            
            if (response.ok && result.status === 'success') {
                const el = document.getElementById(`skill-${id}`);
                if (el) {
                    const categoryList = el.parentElement;
                    el.remove();
                    
                    // If category card has no skills left, remove category card entirely
                    if (categoryList && categoryList.querySelectorAll('.skill-item').length === 0) {
                        categoryList.parentElement.remove();
                    }
                }
            } else {
                alert(`Delete failed: ${result.message}`);
            }
        } catch (err) {
            alert(`Error deleting: ${err.message}`);
        }
    });
}

function deleteSkillCategory(categoryKey, categoryDisplay) {
    openConfirmDeleteModal(`Are you sure you want to delete the entire category "${categoryDisplay}" and all skills inside it?`, async () => {
        try {
            const response = await fetch('/api/skills/delete-category/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': window.csrfToken
                },
                body: JSON.stringify({ category: categoryKey })
            });
            
            const result = await response.json();
            
            if (response.ok && result.status === 'success') {
                const catCard = document.querySelector(`[data-category-display="${categoryDisplay}"]`);
                if (catCard) {
                    catCard.remove();
                }
                
                // Check if skills grid is empty
                const grid = document.getElementById('skills-grid-container');
                if (grid && grid.querySelectorAll('.skills-category').length === 0) {
                    grid.innerHTML = '<p id="skills-empty-msg" style="text-align: center; color: var(--text-secondary); grid-column: 1 / -1;">No skills added yet.</p>';
                }
            } else {
                alert(`Delete failed: ${result.message}`);
            }
        } catch (err) {
            alert(`Error deleting category: ${err.message}`);
        }
    });
}

function updateSkillDOM(data, isUpdate) {
    const grid = document.getElementById('skills-grid-container');
    const emptyMsg = document.getElementById('skills-empty-msg');
    if (emptyMsg) emptyMsg.remove();
    
    // Find skill category card by data-category-display attribute
    let catCard = grid.querySelector(`[data-category-display="${data.category_display}"]`);
    
    // If category card doesn't exist, create one
    if (!catCard) {
        catCard = document.createElement('div');
        catCard.className = 'glass-card skills-category';
        catCard.setAttribute('data-category-display', data.category_display);
        
        // Pick an icon based on category key
        let iconClass = 'fa-solid fa-screwdriver-wrench';
        if (data.category === 'Frontend') iconClass = 'fa-solid fa-desktop';
        else if (data.category === 'Backend') iconClass = 'fa-solid fa-server';
        else if (data.category === 'Database') iconClass = 'fa-solid fa-database';
        else if (data.category === 'Languages') iconClass = 'fa-solid fa-code';
        
        catCard.innerHTML = `
            <h3><i class="${iconClass}"></i> ${data.category_display}</h3>
            <div class="skills-list"></div>
        `;
        grid.appendChild(catCard);
    }
    
    const list = catCard.querySelector('.skills-list');
    
    const skillItemHTML = `
        <div class="skill-info">
            <span class="skill-name">${data.name}</span>
            <div class="skill-actions-wrapper">
                <span class="skill-value">${data.proficiency}%</span>
                <div class="skill-item-actions admin-only">
                    <button class="btn-icon-edit" onclick="openSkillModal(${data.id})"><i class="fa-solid fa-pencil"></i></button>
                    <button class="btn-icon-delete" onclick="deleteSkill(${data.id})"><i class="fa-solid fa-trash"></i></button>
                </div>
            </div>
        </div>
        <div class="skill-bar-bg">
            <div class="skill-bar-fill" data-value="${data.proficiency}" style="width: ${data.proficiency}%;"></div>
        </div>
    `;
    
    if (isUpdate) {
        // Find if it was in a different category previously and needs to move
        const oldItem = document.getElementById(`skill-${data.id}`);
        if (oldItem) {
            const oldCategoryList = oldItem.parentElement;
            
            // Check if category changed
            if (oldCategoryList !== list) {
                oldItem.remove();
                // clean up old empty category
                if (oldCategoryList.querySelectorAll('.skill-item').length === 0) {
                    oldCategoryList.parentElement.remove();
                }
                
                // Add to new list
                createSkillItem(data, list);
            } else {
                // Category unchanged, update item
                oldItem.innerHTML = skillItemHTML;
                oldItem.setAttribute('data-name', data.name);
                oldItem.setAttribute('data-category', data.category);
                oldItem.setAttribute('data-proficiency', data.proficiency);
                oldItem.setAttribute('data-icon', data.icon);
            }
        }
    } else {
        createSkillItem(data, list);
    }
}

function createSkillItem(data, listContainer) {
    const item = document.createElement('div');
    item.className = 'skill-item';
    item.id = `skill-${data.id}`;
    item.setAttribute('data-id', data.id);
    item.setAttribute('data-name', data.name);
    item.setAttribute('data-category', data.category);
    item.setAttribute('data-proficiency', data.proficiency);
    item.setAttribute('data-icon', data.icon);
    item.innerHTML = `
        <div class="skill-info">
            <span class="skill-name">${data.name}</span>
            <div class="skill-actions-wrapper">
                <span class="skill-value">${data.proficiency}%</span>
                <div class="skill-item-actions admin-only">
                    <button class="btn-icon-edit" onclick="openSkillModal(${data.id})"><i class="fa-solid fa-pencil"></i></button>
                    <button class="btn-icon-delete" onclick="deleteSkill(${data.id})"><i class="fa-solid fa-trash"></i></button>
                </div>
            </div>
        </div>
        <div class="skill-bar-bg">
            <div class="skill-bar-fill" data-value="${data.proficiency}" style="width: ${data.proficiency}%;"></div>
        </div>
    `;
    
    listContainer.appendChild(item);
}


// ------------------------------------------------------------------------------
// PROJECTS CRUD
// ------------------------------------------------------------------------------

function openProjectModal(id = null) {
    const form = document.getElementById('projectForm');
    const title = document.getElementById('projectModalTitle');
    
    form.reset();
    clearFormErrors('projectForm');
    
    if (id) {
        const card = document.getElementById(`project-${id}`);
        if (!card) return;
        
        document.getElementById('project_id').value = id;
        document.getElementById('project_title').value = card.getAttribute('data-title');
        document.getElementById('project_description').value = card.getAttribute('data-description');
        document.getElementById('project_technologies').value = card.getAttribute('data-technologies');
        document.getElementById('project_live_url').value = card.getAttribute('data-live_url');
        document.getElementById('project_github_url').value = card.getAttribute('data-github_url');
        document.getElementById('project_order').value = card.getAttribute('data-order');
        
        title.textContent = 'Edit Project';
    } else {
        document.getElementById('project_id').value = '';
        title.textContent = 'Add Project';
    }
    
    openModal('projectModal');
}

async function saveProject(event) {
    event.preventDefault();
    const form = document.getElementById('projectForm');
    const formData = new FormData(form);
    const id = document.getElementById('project_id').value;
    
    const url = id ? `/api/projects/${id}/` : '/api/projects/';
    
    try {
        const response = await fetch(url, {
            method: 'POST',
            headers: {
                'X-CSRFToken': window.csrfToken
            },
            body: formData
        });
        
        const result = await response.json();
        
        if (response.ok && result.status === 'success') {
            closeModal('projectModal');
            updateProjectDOM(result.data, !!id);
        } else {
            handleApiError('projectForm', result);
        }
    } catch (err) {
        alert(`Error saving project: ${err.message}`);
    }
}

function deleteProject(id) {
    openConfirmDeleteModal('Are you sure you want to delete this project?', async () => {
        try {
            const response = await fetch(`/api/projects/${id}/`, {
                method: 'DELETE',
                headers: {
                    'X-CSRFToken': window.csrfToken
                }
            });
            
            const result = await response.json();
            
            if (response.ok && result.status === 'success') {
                const card = document.getElementById(`project-${id}`);
                if (card) card.remove();
                
                const container = document.getElementById('projects-grid-container');
                if (container && container.querySelectorAll('.project-card').length === 0) {
                    container.innerHTML = '<p id="projects-empty-msg" style="text-align: center; color: var(--text-secondary); grid-column: 1 / -1;">No projects listed.</p>';
                }
            } else {
                alert(`Delete failed: ${result.message}`);
            }
        } catch (err) {
            alert(`Error deleting: ${err.message}`);
        }
    });
}

function updateProjectDOM(data, isUpdate) {
    const container = document.getElementById('projects-grid-container');
    const emptyMsg = document.getElementById('projects-empty-msg');
    if (emptyMsg) emptyMsg.remove();
    
    const tagsHTML = data.technologies_list.map(tech => `<span class="project-tag">${tech}</span>`).join(' ');
    
    const linksHTML = `
        ${data.github_url ? `<a href="${data.github_url}" target="_blank" class="project-link"><i class="fa-brands fa-github"></i> Source</a>` : ''}
        ${data.live_url ? `<a href="${data.live_url}" target="_blank" class="project-link"><i class="fa-solid fa-arrow-up-right-from-square"></i> Demo</a>` : ''}
    `;
    
    // If updating, find current image source if image was not changed/returned empty in response
    let imageSrc = data.image;
    if (isUpdate && !imageSrc) {
        const card = document.getElementById(`project-${data.id}`);
        if (card) {
            const img = card.querySelector('.project-image img');
            if (img) imageSrc = img.getAttribute('src');
        }
    }
    if (!imageSrc) {
        imageSrc = '/static/images/placeholder-project.png'; // default placeholder fallback
    }
    
    const cardHTML = `
        <div class="card-edit-actions admin-only">
            <button class="btn-card-edit" onclick="openProjectModal(${data.id})"><i class="fa-solid fa-pencil"></i></button>
            <button class="btn-card-delete" onclick="deleteProject(${data.id})"><i class="fa-solid fa-trash"></i></button>
        </div>
        <div class="project-image">
            <img src="${imageSrc}" alt="${data.title}">
        </div>
        <div class="project-content">
            <div class="project-tags">
                ${tagsHTML}
            </div>
            <h3 class="project-title">${data.title}</h3>
            <p class="project-desc">${data.description}</p>
            <div class="project-links">
                ${linksHTML}
            </div>
        </div>
    `;
    
    if (isUpdate) {
        const card = document.getElementById(`project-${data.id}`);
        if (card) {
            card.innerHTML = cardHTML;
            card.setAttribute('data-title', data.title);
            card.setAttribute('data-description', data.description);
            card.setAttribute('data-technologies', data.technologies);
            card.setAttribute('data-live_url', data.live_url);
            card.setAttribute('data-github_url', data.github_url);
            card.setAttribute('data-order', data.order);
        }
    } else {
        const item = document.createElement('div');
        item.className = 'glass-card project-card';
        item.id = `project-${data.id}`;
        item.setAttribute('data-id', data.id);
        item.setAttribute('data-title', data.title);
        item.setAttribute('data-description', data.description);
        item.setAttribute('data-technologies', data.technologies);
        item.setAttribute('data-live_url', data.live_url);
        item.setAttribute('data-github_url', data.github_url);
        item.setAttribute('data-order', data.order);
        item.innerHTML = cardHTML;
        
        container.appendChild(item);
    }
}
