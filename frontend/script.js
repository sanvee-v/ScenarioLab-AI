/**
 * ScenarioLab AI - Frontend Application
 * Handles SPA navigation, real-time roleplay chat, Gemini API requests,
 * and localStorage simulation history.
 */

// API Base URL (auto-detects same origin or localhost:8000)
const API_BASE_URL = window.location.origin.includes('8000') || window.location.protocol === 'file:' 
  ? 'http://127.0.0.1:8000' 
  : window.location.origin;

// Application State
const state = {
  currentView: 'viewDashboard',
  apiHealth: { configured: false, mode: 'Checking...' },
  currentScenario: null,
  chatMessages: [], // [{role: 'assistant'|'user', content: '...'}]
  isAiResponding: false,
  selectedCategory: 'Job Interview',
  selectedDifficulty: 'Intermediate',
  selectedPersonality: 'Professional',
  currentEvaluation: null
};

const STORAGE_KEY = 'scenariolab_simulations_v1';

// ==========================================================================
// Initialization & Event Listeners
// ==========================================================================

document.addEventListener('DOMContentLoaded', () => {
  initNavigation();
  initDashboardEvents();
  initSetupEvents();
  initBriefEvents();
  initChatEvents();
  initEvaluationEvents();
  initHistoryEvents();

  // Initial data loads
  checkApiHealth();
  updateDashboardStats();
});

// ==========================================================================
// Navigation & SPA Views
// ==========================================================================

function switchView(viewId) {
  document.querySelectorAll('.view-section').forEach(view => {
    view.classList.remove('active');
  });

  const target = document.getElementById(viewId);
  if (target) {
    target.classList.add('active');
    state.currentView = viewId;
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  // Refresh stats if returning to dashboard
  if (viewId === 'viewDashboard') {
    updateDashboardStats();
  }
}

function initNavigation() {
  document.getElementById('navHome').addEventListener('click', () => switchView('viewDashboard'));
  document.getElementById('navNewSimBtn').addEventListener('click', () => openSetupWithCategory('Job Interview'));
  document.getElementById('navHistoryBtn').addEventListener('click', () => {
    renderHistoryTable();
    switchView('viewHistory');
  });
}

// ==========================================================================
// API Health Check
// ==========================================================================

async function checkApiHealth() {
  const badge = document.getElementById('systemStatusBadge');
  const dot = badge.querySelector('.status-dot');
  const label = document.getElementById('statusLabel');

  try {
    const res = await fetch(`${API_BASE_URL}/api/health`);
    if (!res.ok) throw new Error('API offline');
    const data = await res.json();
    
    state.apiHealth = data;
    dot.classList.remove('pulse');

    if (data.gemini_configured) {
      dot.className = 'status-dot connected';
      label.textContent = 'Gemini 2.5 Active';
      badge.title = `Connected to live Gemini API (${data.model})`;
    } else {
      dot.className = 'status-dot demo';
      label.textContent = 'Demo Simulation Mode';
      badge.title = 'Running in Demo Mode. Add GEMINI_API_KEY in .env for live AI.';
    }
  } catch (err) {
    dot.className = 'status-dot';
    label.textContent = 'Backend Offline';
    badge.title = 'Unable to reach backend at ' + API_BASE_URL;
  }
}

// ==========================================================================
// Dashboard View & Category Selection
// ==========================================================================

function initDashboardEvents() {
  document.getElementById('heroStartBtn').addEventListener('click', () => openSetupWithCategory('Job Interview'));
  document.getElementById('heroHistoryBtn').addEventListener('click', () => {
    renderHistoryTable();
    switchView('viewHistory');
  });
  document.getElementById('dashViewAllHistoryBtn').addEventListener('click', () => {
    renderHistoryTable();
    switchView('viewHistory');
  });

  // Category cards click
  document.querySelectorAll('.category-card').forEach(card => {
    card.addEventListener('click', () => {
      const cat = card.getAttribute('data-category');
      openSetupWithCategory(cat);
    });
  });
}

function openSetupWithCategory(categoryName) {
  state.selectedCategory = categoryName;

  // Highlight active chip
  document.querySelectorAll('#setupCategoryChips .chip').forEach(chip => {
    if (chip.getAttribute('data-value') === categoryName) {
      chip.classList.add('active');
    } else {
      chip.classList.remove('active');
    }
  });

  switchView('viewSetup');
}

function updateDashboardStats() {
  const history = getSavedSimulations();
  const count = history.length;
  
  document.getElementById('statTotalSims').textContent = count;
  document.getElementById('historyCounterBadge').textContent = count;

  if (count === 0) {
    document.getElementById('statAvgScore').textContent = '0%';
    document.getElementById('statTopCategory').textContent = '-';
  } else {
    const sum = history.reduce((acc, item) => acc + (item.overall_score || 0), 0);
    const avg = Math.round(sum / count);
    document.getElementById('statAvgScore').textContent = `${avg}%`;

    // Find most frequent category
    const catCounts = {};
    history.forEach(item => {
      catCounts[item.category] = (catCounts[item.category] || 0) + 1;
    });
    const topCat = Object.keys(catCounts).reduce((a, b) => catCounts[a] > catCounts[b] ? a : b);
    document.getElementById('statTopCategory').textContent = topCat;
  }

  // Render recent runs list (max 3)
  const recentContainer = document.getElementById('recentSimulationsList');
  if (count === 0) {
    recentContainer.innerHTML = `
      <div style="grid-column: 1 / -1; padding: 2rem; text-align: center; color: var(--text-muted); background: var(--bg-card); border-radius: var(--radius-md); border: 1px dashed var(--border-color);">
        <i class="fa-solid fa-gamepad" style="font-size: 1.5rem; margin-bottom: 0.5rem; color: var(--primary);"></i>
        <p>No simulations completed yet. Choose a category above to start your first roleplay!</p>
      </div>
    `;
    return;
  }

  const recent = history.slice(0, 3);
  recentContainer.innerHTML = recent.map(item => `
    <div class="recent-sim-item" onclick="openPastEvaluation('${item.id}')">
      <div class="recent-sim-left">
        <span class="recent-cat-tag">${escapeHtml(item.category)}</span>
        <span class="recent-sim-title">${escapeHtml(item.scenario_title)}</span>
        <span class="recent-sim-date">${formatDate(item.timestamp)}</span>
      </div>
      <div class="recent-score-pill" title="Overall score: ${item.overall_score}/100">
        ${item.overall_score}
      </div>
    </div>
  `).join('');
}

// ==========================================================================
// Setup View
// ==========================================================================

function initSetupEvents() {
  document.getElementById('setupBackBtn').addEventListener('click', () => switchView('viewDashboard'));
  document.getElementById('setupCancelBtn').addEventListener('click', () => switchView('viewDashboard'));

  // Category chip clicks
  document.querySelectorAll('#setupCategoryChips .chip').forEach(chip => {
    chip.addEventListener('click', () => {
      document.querySelectorAll('#setupCategoryChips .chip').forEach(c => c.classList.remove('active'));
      chip.classList.add('active');
      state.selectedCategory = chip.getAttribute('data-value');
    });
  });

  // Difficulty radio cards
  document.querySelectorAll('#setupDifficultyRadios .radio-card').forEach(card => {
    card.addEventListener('click', () => {
      document.querySelectorAll('#setupDifficultyRadios .radio-card').forEach(c => c.classList.remove('active'));
      card.classList.add('active');
      const radio = card.querySelector('input[type="radio"]');
      radio.checked = true;
      state.selectedDifficulty = radio.value;
    });
  });

  // Personality radio cards
  document.querySelectorAll('#setupPersonalityRadios .radio-card').forEach(card => {
    card.addEventListener('click', () => {
      document.querySelectorAll('#setupPersonalityRadios .radio-card').forEach(c => c.classList.remove('active'));
      card.classList.add('active');
      const radio = card.querySelector('input[type="radio"]');
      radio.checked = true;
      state.selectedPersonality = radio.value;
    });
  });

  // Generate Scenario Button
  document.getElementById('generateScenarioBtn').addEventListener('click', handleGenerateScenario);
}

async function handleGenerateScenario() {
  const customPrompt = document.getElementById('customScenarioInput').value.trim();

  showLoading('Crafting Simulation...', 'Consulting Google Gemini AI to construct a high-fidelity scenario...');

  try {
    const res = await fetch(`${API_BASE_URL}/api/generate-scenario`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        category: state.selectedCategory,
        difficulty: state.selectedDifficulty,
        personality: state.selectedPersonality,
        custom_prompt: customPrompt
      })
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || 'Failed to generate scenario.');
    }

    const scenario = await res.json();
    state.currentScenario = scenario;

    hideLoading();
    renderBrief(scenario);
    switchView('viewBrief');
  } catch (err) {
    hideLoading();
    showToast(err.message || 'Error generating scenario', 'error');
  }
}

// ==========================================================================
// Scenario Brief Preview
// ==========================================================================

function initBriefEvents() {
  document.getElementById('briefRegenBtn').addEventListener('click', handleGenerateScenario);
  document.getElementById('briefBeginChatBtn').addEventListener('click', startSimulationChat);
}

function renderBrief(scenario) {
  document.getElementById('briefCategoryBadge').textContent = scenario.category;
  document.getElementById('briefTitle').textContent = scenario.title;
  document.getElementById('briefCharName').textContent = scenario.character_name;
  document.getElementById('briefCharPersonality').textContent = scenario.character_personality;
  document.getElementById('briefCharRole').textContent = scenario.character_role;
  document.getElementById('briefSituation').textContent = scenario.situation;
  document.getElementById('briefObjective').textContent = scenario.user_objective;
}

// ==========================================================================
// Interactive Chat Simulation
// ==========================================================================

function initChatEvents() {
  // Toggle objective drawer
  document.getElementById('chatToggleObjectiveBtn').addEventListener('click', () => {
    const drawer = document.getElementById('chatObjectiveDrawer');
    drawer.classList.toggle('open');
  });

  // End simulation button
  document.getElementById('chatEndSimulationBtn').addEventListener('click', handleEndSimulation);

  // Send message on click
  document.getElementById('chatSendBtn').addEventListener('click', handleSendMessage);

  // Send message on Enter (Shift+Enter for newline)
  const textarea = document.getElementById('chatInputText');
  textarea.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  });

  // Auto-resize textarea
  textarea.addEventListener('input', () => {
    textarea.style.height = 'auto';
    textarea.style.height = `${Math.min(textarea.scrollHeight, 120)}px`;
  });
}

function startSimulationChat() {
  const scenario = state.currentScenario;
  if (!scenario) return;

  // Reset chat state
  state.chatMessages = [];
  state.isAiResponding = false;

  // Setup header
  document.getElementById('chatHeaderName').textContent = scenario.character_name;
  document.getElementById('chatHeaderCategory').textContent = scenario.category;
  document.getElementById('chatHeaderRole').textContent = scenario.character_role;
  document.getElementById('chatDrawerObjectiveText').textContent = scenario.user_objective;
  document.getElementById('typingName').textContent = `${scenario.character_name} is typing`;

  // Clear messages viewport
  const viewport = document.getElementById('chatMessagesViewport');
  viewport.innerHTML = '';

  // Add initial AI character message
  const initialMsg = {
    role: 'assistant',
    content: scenario.initial_message
  };
  state.chatMessages.push(initialMsg);
  appendChatMessage('assistant', scenario.initial_message, scenario.character_name);

  updateMessageCounter();
  switchView('viewChat');

  // Focus input
  setTimeout(() => {
    document.getElementById('chatInputText').focus();
  }, 200);
}

function appendChatMessage(role, content, senderName) {
  const viewport = document.getElementById('chatMessagesViewport');
  const msgDiv = document.createElement('div');
  msgDiv.className = `chat-msg ${role === 'user' ? 'msg-user' : 'msg-ai'}`;

  const icon = role === 'user' ? 'fa-user' : 'fa-robot';

  msgDiv.innerHTML = `
    <div class="msg-avatar">
      <i class="fa-solid ${icon}"></i>
    </div>
    <div class="msg-body">
      <span class="msg-sender">${escapeHtml(senderName)}</span>
      <div class="msg-bubble">${escapeHtml(content).replace(/\n/g, '<br>')}</div>
    </div>
  `;

  viewport.appendChild(msgDiv);
  viewport.scrollTop = viewport.scrollHeight;
}

async function handleSendMessage() {
  if (state.isAiResponding) return;

  const textarea = document.getElementById('chatInputText');
  const userText = textarea.value.trim();

  if (!userText) {
    showToast('Please type a response before sending.', 'info');
    textarea.focus();
    return;
  }

  // Clear input
  textarea.value = '';
  textarea.style.height = 'auto';

  // Append user message
  state.chatMessages.push({ role: 'user', content: userText });
  appendChatMessage('user', userText, 'You');
  updateMessageCounter();

  // Set typing indicator
  setTyping(true);

  try {
    const res = await fetch(`${API_BASE_URL}/api/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        scenario_id: state.currentScenario.scenario_id,
        category: state.currentScenario.category,
        character_name: state.currentScenario.character_name,
        character_role: state.currentScenario.character_role,
        character_personality: state.currentScenario.character_personality,
        user_objective: state.currentScenario.user_objective,
        situation: state.currentScenario.situation,
        messages: state.chatMessages.slice(0, -1), // previous history
        user_message: userText
      })
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || 'Failed to get AI response');
    }

    const data = await res.json();
    const reply = data.reply || '...';

    // Append AI reply
    state.chatMessages.push({ role: 'assistant', content: reply });
    appendChatMessage('assistant', reply, state.currentScenario.character_name);
    updateMessageCounter();
  } catch (err) {
    showToast(err.message || 'Error sending message', 'error');
  } finally {
    setTyping(false);
    textarea.focus();
  }
}

function setTyping(isTyping) {
  state.isAiResponding = isTyping;
  const indicator = document.getElementById('typingIndicator');
  const sendBtn = document.getElementById('chatSendBtn');

  if (isTyping) {
    indicator.classList.add('active');
    sendBtn.disabled = true;
    const viewport = document.getElementById('chatMessagesViewport');
    viewport.scrollTop = viewport.scrollHeight;
  } else {
    indicator.classList.remove('active');
    sendBtn.disabled = false;
  }
}

function updateMessageCounter() {
  const userCount = state.chatMessages.filter(m => m.role === 'user').length;
  document.getElementById('messageCounter').textContent = `User Responses: ${userCount}`;
}

async function handleEndSimulation() {
  const userCount = state.chatMessages.filter(m => m.role === 'user').length;
  
  if (userCount === 0) {
    if (!confirm('You have not answered yet. Do you still wish to end and evaluate this simulation?')) {
      return;
    }
  }

  showLoading('Evaluating Performance...', 'Analyzing your communication, problem-solving, clarity, and composure with Gemini...');

  try {
    const res = await fetch(`${API_BASE_URL}/api/evaluate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        category: state.currentScenario.category,
        scenario_title: state.currentScenario.title,
        user_objective: state.currentScenario.user_objective,
        situation: state.currentScenario.situation,
        character_name: state.currentScenario.character_name,
        character_role: state.currentScenario.character_role,
        messages: state.chatMessages
      })
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || 'Evaluation failed.');
    }

    const evaluation = await res.json();
    state.currentEvaluation = evaluation;

    // Save to localStorage
    const savedRecord = saveSimulationToHistory({
      id: 'sim_' + Date.now(),
      category: state.currentScenario.category,
      scenario_title: state.currentScenario.title,
      timestamp: new Date().toISOString(),
      overall_score: evaluation.overall_score,
      evaluation: evaluation,
      scenario: state.currentScenario,
      messages: state.chatMessages
    });

    hideLoading();
    renderEvaluation(evaluation, state.currentScenario, state.chatMessages, new Date().toISOString());
    switchView('viewEvaluation');
  } catch (err) {
    hideLoading();
    showToast(err.message || 'Error evaluating simulation', 'error');
  }
}

// ==========================================================================
// AI Evaluation Report
// ==========================================================================

function initEvaluationEvents() {
  document.getElementById('evalTryAgainBtn').addEventListener('click', () => {
    openSetupWithCategory(state.currentScenario ? state.currentScenario.category : 'Job Interview');
  });

  document.getElementById('evalDashboardBtn').addEventListener('click', () => {
    switchView('viewDashboard');
  });

  document.getElementById('evalStartSuggestedBtn').addEventListener('click', () => {
    const suggested = document.getElementById('evalSuggestedNext').textContent;
    // Extract category if formatted like "Negotiation – Enterprise..."
    let cat = 'Negotiation';
    if (suggested.includes('Interview')) cat = 'Job Interview';
    else if (suggested.includes('Customer')) cat = 'Customer Handling';
    else if (suggested.includes('Leadership')) cat = 'Leadership';
    else if (suggested.includes('Public')) cat = 'Public Speaking';
    else if (suggested.includes('Negotiation')) cat = 'Negotiation';

    openSetupWithCategory(cat);
  });
}

function renderEvaluation(evaluation, scenario, messages, timestamp) {
  document.getElementById('evalScenarioTitle').textContent = scenario.title || 'Simulation Report';
  document.getElementById('evalCategoryBadge').textContent = scenario.category || 'General';
  document.getElementById('evalTimestamp').textContent = formatDate(timestamp);
  
  // Overall score
  const overall = evaluation.overall_score || 75;
  document.getElementById('evalOverallScore').textContent = overall;
  
  // Grade descriptor
  let grade = 'Proficient Execution';
  if (overall >= 90) grade = 'Masterful Performance';
  else if (overall >= 80) grade = 'Strong & Effective';
  else if (overall >= 70) grade = 'Competent Execution';
  else if (overall >= 60) grade = 'Developing Skills';
  else grade = 'Needs Practice';
  document.getElementById('evalScoreGrade').textContent = grade;

  // Breakdown progress bars
  setMetric('evalValComm', 'evalBarComm', evaluation.communication_score || 80);
  setMetric('evalValClarity', 'evalBarClarity', evaluation.clarity_score || 75);
  setMetric('evalValPS', 'evalBarPS', evaluation.problem_solving_score || 85);
  setMetric('evalValProf', 'evalBarProf', evaluation.professionalism_score || 90);

  // 3 Strengths
  const strengthsList = document.getElementById('evalStrengthsList');
  strengthsList.innerHTML = (evaluation.strengths || []).map(s => `<li>${escapeHtml(s)}</li>`).join('');

  // 3 Weaknesses
  const weakList = document.getElementById('evalWeaknessesList');
  weakList.innerHTML = (evaluation.weaknesses || []).map(w => `<li>${escapeHtml(w)}</li>`).join('');

  // 3 Tips
  const tipsList = document.getElementById('evalTipsList');
  tipsList.innerHTML = (evaluation.tips || []).map(t => `<li>${escapeHtml(t)}</li>`).join('');

  // Final feedback & suggested next
  document.getElementById('evalFinalFeedback').textContent = evaluation.final_feedback || 'No summary available.';
  document.getElementById('evalSuggestedNext').textContent = evaluation.suggested_next || 'Customer Handling';

  // Render Transcript Accordion
  const transcriptDiv = document.getElementById('evalTranscriptContent');
  transcriptDiv.innerHTML = (messages || []).map(m => `
    <div class="transcript-item ${m.role === 'user' ? 'user' : 'ai'}">
      <span class="speaker">${m.role === 'user' ? 'You' : escapeHtml(scenario.character_name || 'AI')}:</span>
      <span class="text">${escapeHtml(m.content)}</span>
    </div>
  `).join('');
}

function setMetric(valId, barId, value) {
  document.getElementById(valId).textContent = `${value}%`;
  const bar = document.getElementById(barId);
  bar.style.width = '0%';
  setTimeout(() => {
    bar.style.width = `${value}%`;
  }, 100);
}

// ==========================================================================
// Simulation History (Browser localStorage)
// ==========================================================================

function initHistoryEvents() {
  document.getElementById('historyBackBtn').addEventListener('click', () => switchView('viewDashboard'));
  document.getElementById('clearHistoryBtn').addEventListener('click', () => {
    if (confirm('Are you sure you want to clear your entire simulation history? This cannot be undone.')) {
      localStorage.removeItem(STORAGE_KEY);
      renderHistoryTable();
      updateDashboardStats();
      showToast('Simulation history cleared.', 'info');
    }
  });
}

function getSavedSimulations() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch (e) {
    return [];
  }
}

function saveSimulationToHistory(item) {
  const history = getSavedSimulations();
  history.unshift(item); // prepend latest
  localStorage.setItem(STORAGE_KEY, JSON.stringify(history));
  return item;
}

function renderHistoryTable() {
  const history = getSavedSimulations();
  const container = document.getElementById('historyTableContainer');

  if (history.length === 0) {
    container.innerHTML = `
      <div class="empty-state">
        <div class="empty-icon"><i class="fa-solid fa-folder-open"></i></div>
        <div class="empty-title">No History Found</div>
        <p class="empty-desc">You have not completed any simulations yet. Finish a simulation to view your evaluations and historical scores here.</p>
        <button class="btn btn-primary" onclick="openSetupWithCategory('Job Interview')">
          <i class="fa-solid fa-play"></i> Start a Simulation
        </button>
      </div>
    `;
    return;
  }

  container.innerHTML = `
    <table class="history-table">
      <thead>
        <tr>
          <th>Category</th>
          <th>Scenario Title</th>
          <th>Date</th>
          <th>Score</th>
          <th>Actions</th>
        </tr>
      </thead>
      <tbody>
        ${history.map(item => `
          <tr>
            <td><span class="badge">${escapeHtml(item.category)}</span></td>
            <td><strong>${escapeHtml(item.scenario_title)}</strong></td>
            <td>${formatDate(item.timestamp)}</td>
            <td><span class="table-score">${item.overall_score}%</span></td>
            <td>
              <div class="table-actions">
                <button class="btn btn-ghost btn-sm" onclick="openPastEvaluation('${item.id}')" title="View Report">
                  <i class="fa-solid fa-chart-pie"></i> View Report
                </button>
                <button class="btn btn-danger btn-sm" onclick="deleteHistoryItem('${item.id}')" title="Delete">
                  <i class="fa-solid fa-trash"></i>
                </button>
              </div>
            </td>
          </tr>
        `).join('')}
      </tbody>
    </table>
  `;
}

window.openPastEvaluation = function(id) {
  const history = getSavedSimulations();
  const record = history.find(h => h.id === id);
  if (!record) {
    showToast('Simulation record not found.', 'error');
    return;
  }

  state.currentScenario = record.scenario || { title: record.scenario_title, category: record.category };
  state.currentEvaluation = record.evaluation;
  state.chatMessages = record.messages || [];

  renderEvaluation(record.evaluation, record.scenario || {}, record.messages || [], record.timestamp);
  switchView('viewEvaluation');
};

window.deleteHistoryItem = function(id) {
  let history = getSavedSimulations();
  history = history.filter(h => h.id !== id);
  localStorage.setItem(STORAGE_KEY, JSON.stringify(history));
  renderHistoryTable();
  updateDashboardStats();
  showToast('Simulation removed from history.', 'info');
};

// ==========================================================================
// Utilities & UI Helpers
// ==========================================================================

function showLoading(title, desc) {
  document.getElementById('loadingTitle').textContent = title;
  document.getElementById('loadingDesc').textContent = desc;
  document.getElementById('loadingModal').classList.add('active');
}

function hideLoading() {
  document.getElementById('loadingModal').classList.remove('active');
}

function showToast(message, type = 'info') {
  const container = document.getElementById('toastContainer');
  const toast = document.createElement('div');
  toast.className = `toast toast-${type}`;

  let icon = 'fa-circle-info';
  if (type === 'success') icon = 'fa-circle-check';
  if (type === 'error') icon = 'fa-circle-exclamation';

  toast.innerHTML = `
    <i class="fa-solid ${icon}"></i>
    <span>${escapeHtml(message)}</span>
  `;

  container.appendChild(toast);
  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateX(20px)';
    toast.style.transition = 'all 0.3s ease';
    setTimeout(() => toast.remove(), 300);
  }, 4000);
}

function formatDate(isoStr) {
  if (!isoStr) return 'Recently';
  try {
    const d = new Date(isoStr);
    return d.toLocaleDateString(undefined, { 
      month: 'short', 
      day: 'numeric', 
      hour: '2-digit', 
      minute: '2-digit' 
    });
  } catch (e) {
    return 'Recently';
  }
}

function escapeHtml(str) {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}
