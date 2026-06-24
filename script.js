document.addEventListener('DOMContentLoaded', () => {
    const API_BASE = 'http://127.0.0.1:5000/api';
    let currentUser = null;
    let savedCareers = [];
    let completedSteps = [];

    const $ = id => document.getElementById(id);
    const qs = sel => document.querySelector(sel);
    const qsa = sel => document.querySelectorAll(sel);

    const categoriesGrid = $('categoriesGrid');
    const searchInput = $('searchInput');
    const searchBtn = $('searchBtn');
    const loginBtn = $('loginBtn');
    const signupBtn = $('signupBtn');
    const loginOverlay = $('loginOverlay');
    const signupOverlay = $('signupOverlay');
    const closeLogin = $('closeLogin');
    const closeSignup = $('closeSignup');
    const loginForm = $('loginForm');
    const signupForm = $('signupForm');
    const roadmapOverlay = $('roadmapOverlay');
    const closeRoadmap = $('closeRoadmap');
    const modalTitle = $('modalTitle');
    const roadmapTimeline = $('roadmapTimeline');
    const resourcesList = $('resourcesList');
    const contactForm = $('contactForm');
    const dashboardSection = $('dashboardSection');
    const logoutBtn = $('logoutBtn');
    const savedCareersList = $('savedCareersList');
    const completedStepsList = $('completedStepsList');
    const recommendedList = $('recommendedList');

    const publicSections = [qs('.hero'), qs('.contact-section')];

    const fetchCategories = async (query = '') => {
        try {
            let url = `${API_BASE}/categories`;
            if (query) url += `?search=${encodeURIComponent(query)}`;
            const res = await fetch(url);
            const data = await res.json();
            window.fetchedCategories = data;
            renderCategories(data);
        } catch (error) {
            console.error("Error fetching categories:", error);
            if (categoriesGrid) {
                categoriesGrid.innerHTML = '<p style="color:red">Failed to load categories. Please check if the backend is running.</p>';
            }
        }
    };

    const renderCategories = (categories) => {
        if (!categoriesGrid) return;
        if (categories.length === 0) {
            categoriesGrid.innerHTML = '<p>No categories found.</p>';
            return;
        }
        categoriesGrid.innerHTML = categories.map(cat => `
            <div class="category-card" data-id="${cat.id}">
                <div class="category-icon">${cat.icon || '📚'}</div>
                <h3>${cat.name}</h3>
                <p>${cat.description}</p>
                <div class="card-actions">
                    <button class="view-roadmap-btn" data-id="${cat.id}">View Roadmap</button>
                    ${currentUser
                        ? `<button class="save-btn ${savedCareers.includes(cat.id) ? 'saved' : ''}" data-id="${cat.id}">
                                ${savedCareers.includes(cat.id) ? '✓ Saved' : '☆ Save'}
                           </button>`
                        : ''}
                </div>
            </div>
        `).join('');

        qsa('.view-roadmap-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const categoryId = btn.getAttribute('data-id');
                loadRoadmap(categoryId);
            });
        });

        qsa('.save-btn').forEach(btn => {
            btn.addEventListener('click', (e) => toggleSave(btn));
        });
    };

    const toggleSave = async (btn) => {
        const id = parseInt(btn.getAttribute('data-id'));
        const isSaving = !savedCareers.includes(id);
        const endpoint = isSaving ? '/user/save' : '/user/unsave';
        try {
            const res = await fetch(`${API_BASE}${endpoint}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username: currentUser, category_id: id })
            });
            const data = await res.json();
            if (data.success) {
                savedCareers = data.saved_careers;
                btn.textContent = isSaving ? '✓ Saved' : '☆ Save';
                btn.classList.toggle('saved', isSaving);
                updateDashboard();
            }
        } catch (error) {
            console.error('Error syncing save:', error);
        }
    };

    const loadRoadmap = async (categoryId) => {
        try {
            const res = await fetch(`${API_BASE}/roadmaps/${categoryId}`);
            if (!res.ok) throw new Error('Roadmap not found');
            const roadmap = await res.json();
            showRoadmapModal(roadmap, categoryId);
        } catch (error) {
            console.error("Error loading roadmap:", error);
            alert('Failed to load roadmap. Please try again.');
        }
    };

    const showRoadmapModal = (roadmap, categoryId) => {
        if (!roadmapOverlay || !modalTitle || !roadmapTimeline) return;

        const category = window.fetchedCategories
            ? window.fetchedCategories.find(c => c.id == categoryId)
            : MOCK_CATEGORIES.find(c => c.id == categoryId);

        modalTitle.textContent = `${category?.name || 'Career'} Roadmap`;

        const modalDesc = $('modalDescription');
        if (modalDesc && category) {
            modalDesc.innerHTML = `
                <p><strong>Who can take it:</strong> ${category.who_can_take || 'Anyone interested in this path.'}</p>
                <p style="margin-top: 8px;"><strong>Related fields:</strong> ${category.related_content || 'N/A'}</p>
            `;
        }

        roadmapTimeline.innerHTML = roadmap.map((step, index) => `
            <div class="timeline-item">
                <div class="timeline-step">Step ${step.step}</div>
                <h4>${step.title}</h4>
                <p>${step.desc}</p>
                <div class="timeline-actions">
                    ${step.resources && step.resources.length > 0 ? `
                        <button class="resources-btn" data-category="${categoryId}" data-step="${step.step}">
                            📚 View Resources
                        </button>
                    ` : ''}
                    ${currentUser ? `
                        <button class="complete-btn ${completedSteps.includes(`${categoryId}-${step.step}`) ? 'done' : ''}"
                                data-key="${categoryId}-${step.step}">
                            ${completedSteps.includes(`${categoryId}-${step.step}`) ? '✓ Done' : '○ Mark Complete'}
                        </button>
                    ` : ''}
                </div>
            </div>
        `).join('');

        qsa('.resources-btn').forEach(btn => {
            btn.addEventListener('click', async (e) => {
                const catId = btn.getAttribute('data-category');
                const stepNum = btn.getAttribute('data-step');
                await loadResources(catId, stepNum);
            });
        });

        qsa('.complete-btn').forEach(btn => {
            btn.addEventListener('click', (e) => toggleComplete(btn));
        });

        roadmapOverlay.style.display = 'flex';
    };

    const toggleComplete = async (btn) => {
        const key = btn.getAttribute('data-key');
        const isCompleting = !completedSteps.includes(key);
        const endpoint = isCompleting ? '/user/complete' : '/user/uncomplete';
        try {
            const res = await fetch(`${API_BASE}${endpoint}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username: currentUser, step_key: key })
            });
            const data = await res.json();
            if (data.success) {
                completedSteps = data.completed_steps;
                btn.textContent = isCompleting ? '✓ Done' : '○ Mark Complete';
                btn.classList.toggle('done', isCompleting);
                updateDashboard();
            }
        } catch (error) {
            console.error('Error syncing complete:', error);
        }
    };

    const loadResources = async (categoryId, step) => {
        try {
            const res = await fetch(`${API_BASE}/resources/${categoryId}/${step}`);
            const resources = await res.json();
            if (resourcesList && resources.length > 0) {
                resourcesList.innerHTML = `
                    <h4>📖 Learning Resources</h4>
                    <ul>
                        ${resources.map(url => `<li><a href="${url}" target="_blank">${url}</a></li>`).join('')}
                    </ul>
                `;
                resourcesList.style.display = 'block';
                setTimeout(() => { resourcesList.style.display = 'none'; }, 10000);
            } else {
                alert('No resources available for this step yet.');
            }
        } catch (error) {
            console.error('Error loading resources:', error);
            alert('Failed to load resources.');
        }
    };

    const updateDashboard = () => {
        if (!currentUser) return;

        savedCareersList.innerHTML = savedCareers.length
            ? savedCareers.map(id => {
                const cat = window.fetchedCategories?.find(c => c.id == id);
                return cat ? `
                    <div class="saved-career-card">
                        <div class="saved-career-info">
                            <span class="saved-career-icon">${cat.icon || '📚'}</span>
                            <span class="saved-career-name">${cat.name}</span>
                        </div>
                        <button class="view-roadmap-btn-sm" data-id="${cat.id}">View Roadmap</button>
                    </div>
                ` : '';
              }).join('')
            : '<li class="empty-state">No saved careers yet. Browse careers and save them!</li>';

        qsa('.view-roadmap-btn-sm').forEach(btn => {
            btn.addEventListener('click', (e) => {
                loadRoadmap(btn.getAttribute('data-id'));
            });
        });

        completedStepsList.innerHTML = completedSteps.length
            ? completedSteps.map(k => `<li>✅ Step ${k.split('-')[1]} of ${window.fetchedCategories?.find(c => c.id == k.split('-')[0])?.name || 'Career'}</li>`).join('')
            : '<li class="empty-state">No progress yet. Start exploring roadmaps!</li>';

        if (savedCareers.length > 0) {
            const firstSaved = window.fetchedCategories?.find(c => c.id == savedCareers[0]);
            const related = window.fetchedCategories?.filter(c =>
                c.id !== firstSaved?.id &&
                savedCareers.indexOf(c.id) === -1
            ).slice(0, 3);
            recommendedList.innerHTML = related?.length
                ? related.map(c => `<li>🔥 ${c.name} — ${c.description}</li>`).join('')
                : '<li class="empty-state">Explore more careers to get recommendations.</li>';
        } else {
            recommendedList.innerHTML = '<li class="empty-state">Save some careers to get personalized recommendations.</li>';
        }
    };

    const showDashboard = async (username) => {
        publicSections.forEach(s => { if (s) s.style.display = 'none'; });
        if (dashboardSection) dashboardSection.style.display = 'block';
        if (loginBtn) loginBtn.textContent = `Welcome, ${username}`;
        if (signupBtn) signupBtn.style.display = 'none';
        try {
            const res = await fetch(`${API_BASE}/user/data`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username })
            });
            const data = await res.json();
            if (data.success) {
                savedCareers = data.saved_careers || [];
                completedSteps = data.completed_steps || [];
            }
        } catch (error) {
            console.error('Error fetching user data:', error);
        }
        updateDashboard();
        renderCategories(window.fetchedCategories || []);
    };

    const showPublicView = () => {
        publicSections.forEach(s => { if (s) s.style.display = ''; });
        if (dashboardSection) dashboardSection.style.display = 'none';
        if (loginBtn) loginBtn.textContent = 'Login';
        if (signupBtn) signupBtn.style.display = '';
    };

    // Login handler
    if (loginForm) {
        loginForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const username = $('loginUser').value.trim();
            const password = $('loginPass').value.trim();
            try {
                const res = await fetch(`${API_BASE}/login`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ username, password })
                });
                const data = await res.json();
                if (data.success) {
                    currentUser = data.user.username;
                    localStorage.setItem('careergen_user', currentUser);
                    loginOverlay.style.display = 'none';
                    loginForm.reset();
                    await showDashboard(currentUser);
                } else {
                    alert('Login failed: ' + data.message);
                }
            } catch (error) {
                alert('Server error: ' + error.message + '. Ensure backend is running.');
            }
        });
    }

    // Signup handler
    if (signupForm) {
        signupForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const username = $('signupUser').value.trim();
            const email = $('signupEmail').value.trim();
            const password = $('signupPass').value.trim();
            try {
                const res = await fetch(`${API_BASE}/register`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ username, email, password })
                });
                const data = await res.json();
                if (data.success) {
                    alert('Registration successful! Please log in.');
                    signupOverlay.style.display = 'none';
                    signupForm.reset();
                    loginOverlay.style.display = 'flex';
                } else {
                    alert('Registration failed: ' + (data.message || 'Please try again.'));
                }
            } catch (error) {
                alert('Server error: ' + error.message);
            }
        });
    }

    // Logout handler
    if (logoutBtn) {
        logoutBtn.addEventListener('click', () => {
            currentUser = null;
            savedCareers = [];
            completedSteps = [];
            localStorage.removeItem('careergen_user');
            showPublicView();
        });
    }

    // Contact form
    if (contactForm) {
        contactForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const name = $('contactName').value;
            const email = $('contactEmail').value;
            const message = $('contactMessage').value;
            try {
                const res = await fetch(`${API_BASE}/contact`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ name, email, message })
                });
                const data = await res.json();
                if (data.success) {
                    alert('Message sent successfully! We will get back to you soon.');
                    contactForm.reset();
                } else {
                    alert('Failed to send message. Please try again.');
                }
            } catch (error) {
                alert('Server error. Please try again.');
            }
        });
    }

    // Search
    if (searchBtn && searchInput) {
        searchBtn.addEventListener('click', () => fetchCategories(searchInput.value));
        searchInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') fetchCategories(searchInput.value);
        });
    }

    // Modal open/close
    if (loginBtn && loginOverlay) loginBtn.addEventListener('click', () => loginOverlay.style.display = 'flex');
    if (closeLogin && loginOverlay) closeLogin.addEventListener('click', () => loginOverlay.style.display = 'none');
    if (signupBtn && signupOverlay) signupBtn.addEventListener('click', () => signupOverlay.style.display = 'flex');
    if (closeSignup && signupOverlay) closeSignup.addEventListener('click', () => signupOverlay.style.display = 'none');
    if (closeRoadmap && roadmapOverlay) {
        closeRoadmap.addEventListener('click', () => {
            roadmapOverlay.style.display = 'none';
            if (resourcesList) resourcesList.style.display = 'none';
        });
    }

    // Click outside to close modals
    window.addEventListener('click', (e) => {
        if (e.target === loginOverlay) loginOverlay.style.display = 'none';
        if (e.target === signupOverlay) signupOverlay.style.display = 'none';
        if (e.target === roadmapOverlay) {
            roadmapOverlay.style.display = 'none';
            if (resourcesList) resourcesList.style.display = 'none';
        }
    });

    const restoreSession = async () => {
        const savedUser = localStorage.getItem('careergen_user');
        if (savedUser) {
            currentUser = savedUser;
            await showDashboard(savedUser);
        }
    };

    const MOCK_CATEGORIES = [
        { id: 1, name: "Information Technology" },
        { id: 2, name: "Software Engineering" },
        { id: 3, name: "Medical" },
        { id: 4, name: "Business" },
        { id: 5, name: "Data Scientist" },
        { id: 6, name: "Digital Marketing" }
    ];

    fetchCategories().then(() => restoreSession());
});
