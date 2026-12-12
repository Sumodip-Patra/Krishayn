'use strict';

const TEHSILS = ['Nagpur', 'Katol', 'Ramtek', 'Umred', 'Hingna', 'Savner', 'Kamptee'];
const SOILS = ['Deep Black', 'Shallow Black', 'Alluvial'];
const WATER = ['Low', 'Medium', 'High'];

if (window.Chart) {
  Chart.defaults.font.family = "'Figtree', system-ui, sans-serif";
  Chart.defaults.color = '#667A6F';
  Chart.defaults.borderColor = '#E6EEE8';
  Chart.defaults.plugins.legend.labels.usePointStyle = true;
  Chart.defaults.plugins.legend.labels.boxWidth = 8;
  Chart.defaults.plugins.tooltip.backgroundColor = '#123524';
  Chart.defaults.elements.bar.borderRadius = 6;
  Chart.defaults.elements.line.borderWidth = 2.5;
  Chart.defaults.elements.point.radius = 2;
}

const $ = (id) => document.getElementById(id);
const charts = {};
const KEYS = { id: 'farmer_id', lang: 'lang' };

const storeGet = (key) => {
  try { return localStorage.getItem(key); } catch { return null; }
};
const storeSet = (key, value) => {
  try { localStorage.setItem(key, value); return true; } catch { return false; }
};
const storeRemove = (key) => {
  try { localStorage.removeItem(key); } catch { /* ignore */ }
};

const state = {
  lang: storeGet(KEYS.lang) || 'en',
  farmer: null,
  weather: null,
  risks: null,
  advisory: null,
  allCrops: [],
  simTimer: null,
};

const I18N = {
  en: {
    btn_lang: 'मराठी',
    app_title: 'Smart Agriculture',
    district: 'Nagpur District',
    nav_profile: 'Profile Setup',
    nav_profile_view: 'View Profile',
    nav_profile_short: 'Profile',
    nav_weather: 'Weather & Risk Dashboard',
    nav_weather_short: 'Weather',
    nav_crops: 'Crop Suitability',
    nav_crops_short: 'Crops',
    nav_compare: 'Compare Crops',
    nav_compare_short: 'Compare',
    profile_sub: 'Tell us about your farm so crop suggestions fit your soil and water.',
    form_title: 'Tell us about your farm',
    all_required: 'All fields required',
    lbl_name: 'Farmer Name',
    ph_name: 'e.g. Ramesh Patil',
    lbl_tehsil: 'Tehsil',
    opt_tehsil: 'Select tehsil',
    lbl_area: 'Land Area (acres)',
    lbl_area_short: 'Land Area',
    ph_area: 'e.g. 5',
    lbl_soil: 'Soil Type',
    opt_soil: 'Select soil type',
    lbl_water: 'Water Availability',
    opt_water: 'Select availability',
    btn_save: 'Save Profile',
    login_title: 'Already Registered? Log In',
    login_hint: 'Enter name & tehsil',
    btn_login: 'Log In',
    your_profile: 'Your Profile',
    btn_logout: 'Log Out',
    weather_sub: 'Live 14-day forecast and risk assessment for your selected tehsil.',
    m_temp: 'Current Temperature',
    m_rain: '7-Day Rainfall',
    m_hum: 'Humidity',
    sim_title: 'Scenario simulation',
    sim_sub: 'Move the sliders to see how risks and the forecast respond.',
    sim_temp: 'Temperature Change',
    sim_rain: 'Rainfall Change',
    risk_drought: 'Drought Risk',
    risk_heat: 'Heat Risk',
    risk_rain: 'Excess Rain Risk',
    hint_rain: 'Driven by 7-day rainfall',
    hint_temp: 'Driven by temperature',
    chart_forecast: '14-Day Weather Forecast',
    chart_forecast_sub: 'Temperature in °C, rainfall in mm.',
    chart_history: 'Historical Weather Comparison',
    chart_history_sub: '5-year monthly average rainfall (mm) for Nagpur.',
    btn_whatsapp: 'Share on WhatsApp',
    compare_sub: 'Pick two or three crops to compare side by side.',
    compare_legend: 'Select 2–3 crops',
    th_crop: 'Crop Name',
    th_sowing: 'Sowing Window',
    th_duration: 'Growing Duration',
    th_water: 'Water Requirement',
    th_season: 'Season',
    chart_duration: 'Growing duration (days)',
    chart_duration_sub: 'Crop duration in days from ML metadata.',
    top_match: 'Top match',
    rank: 'Rank',
    match: 'match',
    days: 'days',
    acres: 'acres',
    farmer_id: 'Farmer ID',
    farm_water: 'Farm water',
    status: 'Status',
    good_fit: 'Good Fit',
    water_deficit: 'Water Deficit',
    loading: 'Loading...',
    err_save_first: 'Save your farm profile in Tab 1 first to get ML crop recommendations.',
    fetching_recs: 'Fetching live weather and ML recommendations...',
    compare_min: 'Select at least 2 crops (up to 3) to compare.',
    compare_max: 'You can compare at most 3 crops. Untick one first.',
    verdict: { SOW_NOW: 'Sow Now', WAIT: 'Wait', AVOID: 'Avoid' },
    levels: { Low: 'Low', Medium: 'Medium', High: 'High' },
    seasons: { Kharif: 'Kharif', Rabi: 'Rabi', Zaid: 'Zaid' },
    soils: { 'Deep Black': 'Deep Black', 'Shallow Black': 'Shallow Black', Alluvial: 'Alluvial' },
    tehsils: { Nagpur: 'Nagpur', Katol: 'Katol', Ramtek: 'Ramtek', Umred: 'Umred', Hingna: 'Hingna', Savner: 'Savner', Kamptee: 'Kamptee' },
    crops: {
      cotton: 'Cotton', rice: 'Rice', maize: 'Maize', pigeonpeas: 'Pigeonpeas (Tur)',
      chickpea: 'Chickpea (Chana)', mungbean: 'Mungbean', blackgram: 'Blackgram',
      orange: 'Nagpur Orange', watermelon: 'Watermelon',
    },
  },
  mr: {
    btn_lang: 'English',
    app_title: 'स्मार्ट कृषी',
    district: 'नागपूर जिल्हा',
    nav_profile: 'प्रोफाइल सेटअप',
    nav_profile_view: 'प्रोफाइल पहा',
    nav_profile_short: 'प्रोफाइल',
    nav_weather: 'हवामान व धोका डॅशबोर्ड',
    nav_weather_short: 'हवामान',
    nav_crops: 'पीक योग्यता',
    nav_crops_short: 'पिके',
    nav_compare: 'पीक तुलना',
    nav_compare_short: 'तुलना',
    profile_sub: 'तुमच्या माती आणि पाण्यानुसार योग्य पिकांची शिफारस मिळवण्यासाठी शेताची माहिती द्या.',
    form_title: 'तुमच्या शेताची माहिती द्या',
    all_required: 'सर्व माहिती आवश्यक',
    lbl_name: 'शेतकऱ्याचे नाव',
    ph_name: 'उदा. रमेश पाटील',
    lbl_tehsil: 'तालुका',
    opt_tehsil: 'तालुका निवडा',
    lbl_area: 'शेत क्षेत्रफळ (एकर)',
    lbl_area_short: 'क्षेत्रफळ',
    ph_area: 'उदा. 5',
    lbl_soil: 'मातीचा प्रकार',
    opt_soil: 'मातीचा प्रकार निवडा',
    lbl_water: 'पाण्याची उपलब्धता',
    opt_water: 'उपलब्धता निवडा',
    btn_save: 'प्रोफाइल जतन करा',
    login_title: 'आधीच नोंदणी केली आहे? लॉग इन करा',
    login_hint: 'नाव आणि तालुका प्रविष्ट करा',
    btn_login: 'लॉग इन करा',
    your_profile: 'तुमचे प्रोफाइल',
    btn_logout: 'लॉग आउट',
    weather_sub: 'तुमच्या तालुक्यासाठी १४ दिवसांचा हवामान अंदाज व धोका मूल्यांकन.',
    m_temp: 'सध्याचे तापमान',
    m_rain: '७ दिवसांचा पाऊस',
    m_hum: 'आर्द्रता',
    sim_title: 'हवामान स्थिती सिम्युलेशन',
    sim_sub: 'धोका आणि अंदाजावरील परिणाम पाहण्यासाठी स्लायडर हलवा.',
    sim_temp: 'तापमान बदल',
    sim_rain: 'पावसातील बदल',
    risk_drought: 'दुष्काळाचा धोका',
    risk_heat: 'उष्णतेचा धोका',
    risk_rain: 'अतिवृष्टीचा धोका',
    hint_rain: '७ दिवसांच्या पावसावर आधारित',
    hint_temp: 'तापमानावर आधारित',
    chart_forecast: '१४ दिवसांचा हवामान अंदाज',
    chart_forecast_sub: 'तापमान °C मध्ये, पाऊस मिमी मध्ये.',
    chart_history: 'ऐतिहासिक हवामान तुलना',
    chart_history_sub: 'नागपूरचा ५ वर्षांचा मासिक सरासरी पाऊस (मिमी).',
    btn_whatsapp: 'व्हॉट्सॲपवर पाठवा',
    compare_sub: 'तुलना करण्यासाठी दोन किंवा तीन पिके निवडा.',
    compare_legend: '२–३ पिके निवडा',
    th_crop: 'पिकाचे नाव',
    th_sowing: 'पेरणीचा कालावधी',
    th_duration: 'पीक कालावधी',
    th_water: 'पाण्याची गरज',
    th_season: 'हंगाम',
    chart_duration: 'पीक कालावधी (दिवस)',
    chart_duration_sub: 'ML डेटावरून पिकाचा कालावधी (दिवस).',
    top_match: 'सर्वोत्तम पर्याय',
    rank: 'क्रमांक',
    match: 'जुळणी',
    days: 'दिवस',
    acres: 'एकर',
    farmer_id: 'शेतकरी आयडी',
    farm_water: 'शेतातील पाणी',
    status: 'स्थिती',
    good_fit: 'योग्य जुळणी',
    water_deficit: 'पाण्याची कमतरता',
    loading: 'लोड होत आहे...',
    err_save_first: 'पीक शिफारसींसाठी आधी टॅब १ मध्ये तुमचे प्रोफाइल जतन करा.',
    fetching_recs: 'ताजे हवामान आणि पीक शिफारसी लोड होत आहेत...',
    compare_min: 'तुलनेसाठी किमान २ पिके (कमाल ३) निवडा.',
    compare_max: 'तुम्ही कमाल ३ पिकांची तुलना करू शकता. आधी एक काढा.',
    verdict: { SOW_NOW: 'पेरणी करा', WAIT: 'थांबा', AVOID: 'टाळा' },
    levels: { Low: 'कमी', Medium: 'मध्यम', High: 'जास्त' },
    seasons: { Kharif: 'खरीप', Rabi: 'रब्बी', Zaid: 'जायद' },
    soils: { 'Deep Black': 'खोल काळी माती', 'Shallow Black': 'उथळ काळी माती', Alluvial: 'गाळाची माती' },
    tehsils: { Nagpur: 'नागपूर', Katol: 'काटोल', Ramtek: 'रामटेक', Umred: 'उमरेड', Hingna: 'हिंगणा', Savner: 'सावनेर', Kamptee: 'कामठी' },
    crops: {
      cotton: 'कापूस', rice: 'धान', maize: 'मका', pigeonpeas: 'तूर',
      chickpea: 'हरभरा', mungbean: 'मूग', blackgram: 'उडीद',
      orange: 'संत्रा', watermelon: 'टरबूज',
    },
  },
};

const T = () => I18N[state.lang] || I18N.en;
const tCrop = (key, fallback) => T().crops[key?.toLowerCase()] || fallback || key;
const tLevel = (lvl) => T().levels[lvl] || lvl || '–';
const tSoil = (soil) => T().soils[soil] || soil || '–';
const tTehsil = (teh) => T().tehsils[teh] || teh || '–';
const tSeason = (season) => T().seasons[season] || season || '–';

const MR_MONTHS = {
  Jan: 'जाने', Feb: 'फेब्रु', Mar: 'मार्च', Apr: 'एप्रिल', May: 'मे', Jun: 'जून',
  Jul: 'जुलै', July: 'जुलै', Aug: 'ऑगस्ट', Sep: 'सप्टें', Oct: 'ऑक्टो', Nov: 'नोव्हें', Dec: 'डिसें',
};
const tWindow = (win) => (state.lang === 'mr' && win
  ? win.replace(/\b(Jan|Feb|Mar|Apr|May|July|Jul|Aug|Sep|Oct|Nov|Dec)\b/g, (m) => MR_MONTHS[m] || m)
  : (win || '–'));

function tRiskReason(reason) {
  if (!reason || state.lang !== 'mr') return reason || '';
  const rules = [
    [/^(\d+) days expected above 40°C$/, (_, n) => `${n} दिवस ४०°C पेक्षा जास्त तापमान अपेक्षित`],
    [/^Peak temperature reaching ([\d.]+)°C$/, (_, t) => `कमाल तापमान ${t}°C पर्यंत पोहोचेल`],
    [/^Temperatures within safe crop range$/, () => 'तापमान पिकांसाठी सुरक्षित मर्यादेत आहे'],
    [/^([\d.]+) mm rainfall expected in 7 days$/, (_, r) => `७ दिवसांत ${r} मिमी पाऊस अपेक्षित`],
    [/^Moderate-heavy rain \(([\d.]+) mm\) in 7 days$/, (_, r) => `७ दिवसांत मध्यम ते जोरदार पाऊस (${r} मिमी)`],
    [/^No heavy rainfall spike expected$/, () => 'अतिवृष्टीची शक्यता नाही'],
    [/^Only ([\d.]+) mm rain expected over 14 days$/, (_, r) => `१४ दिवसांत फक्त ${r} मिमी पाऊस अपेक्षित`],
    [/^Low rainfall \(([\d.]+) mm\) over 14 days$/, (_, r) => `१४ दिवसांत कमी पाऊस (${r} मिमी)`],
    [/^Adequate moisture expected over 14 days$/, () => '१४ दिवसांत पुरेसा ओलावा अपेक्षित'],
  ];
  for (const [re, fn] of rules) {
    const m = reason.match(re);
    if (m) return fn(...m);
  }
  return reason;
}

function applyLanguage() {
  const t = T();
  document.documentElement.lang = state.lang;
  $('lang-label').textContent = t.btn_lang;

  document.querySelectorAll('[data-i18n]').forEach((el) => {
    const key = el.dataset.i18n;
    if (t[key]) el.textContent = t[key];
  });
  document.querySelectorAll('[data-i18n-placeholder]').forEach((el) => {
    const key = el.dataset.i18nPlaceholder;
    if (t[key]) el.placeholder = t[key];
  });

  updateSelectLabels('tehsil', TEHSILS, tTehsil);
  updateSelectLabels('login-tehsil', TEHSILS, tTehsil);
  updateSelectLabels('soil', SOILS, tSoil);
  updateSelectLabels('water', WATER, tLevel);

  renderProfileView(state.farmer);
  if (state.risks || state.weather) applyRisks(state.risks || state.weather.risks);
  if (state.advisory) renderAdvisoryCards(state.advisory);
  if (state.allCrops.length) updateCheckLabels();
  if ($('compare').classList.contains('active')) renderCompare();
}

function toggleLanguage() {
  state.lang = state.lang === 'en' ? 'mr' : 'en';
  storeSet(KEYS.lang, state.lang);
  applyLanguage();
}

async function api(path, options = {}) {
  const res = await fetch(path, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || `Request failed (${res.status})`);
  return data;
}

function fillSelect(id, items, labelFn) {
  const select = $(id);
  items.forEach((v) => {
    const o = document.createElement('option');
    o.value = v;
    o.textContent = labelFn ? labelFn(v) : v;
    select.appendChild(o);
  });
}

function updateSelectLabels(id, items, labelFn) {
  const select = $(id);
  [...select.options].forEach((opt) => {
    if (opt.value && items.includes(opt.value)) opt.textContent = labelFn(opt.value);
  });
}

function activeTehsil() {
  return state.farmer?.tehsil || $('tehsil').value || 'Nagpur';
}

function showTab(id) {
  document.querySelectorAll('.tab').forEach((t) => t.classList.toggle('active', t.id === id));
  document.querySelectorAll('.nav-btn').forEach((b) => {
    const on = b.dataset.tab === id;
    b.classList.toggle('active', on);
    b.toggleAttribute('aria-current', on);
  });
  if (id === 'weather') loadWeather();
  if (id === 'crops') renderCrops();
  if (id === 'compare') renderCompare();
}

/* ---------- Tab 1: Farmer Profile ---------- */
function readForm() {
  return {
    name: $('name').value.trim(),
    tehsil: $('tehsil').value,
    soil_type: $('soil').value,
    water_availability: $('water').value,
    land_area_acres: parseFloat($('area').value),
  };
}

function validate(v) {
  const e = {};
  if (v.name.length < 2) e.name = 'Enter the farmer name (at least 2 characters).';
  if (!TEHSILS.includes(v.tehsil)) e.tehsil = 'Select a tehsil.';
  if (!SOILS.includes(v.soil_type)) e.soil = 'Select a soil type.';
  if (!WATER.includes(v.water_availability)) e.water = 'Select water availability.';
  if (!(v.land_area_acres >= 0.1 && v.land_area_acres <= 1000)) e.area = 'Enter land area between 0.1 and 1000 acres.';
  return e;
}

function showErrors(errors) {
  ['name', 'tehsil', 'soil', 'water', 'area'].forEach((f) => {
    $('err-' + f).textContent = errors[f] || '';
    $(f).closest('.field').classList.toggle('invalid', Boolean(errors[f]));
  });
}

function renderProfileView(farmer) {
  const t = T();
  const loggedIn = Boolean(farmer);
  $('profile-form').hidden = loggedIn;
  $('login-form').hidden = loggedIn;
  $('profile-view').hidden = !loggedIn;
  const navFull = document.querySelector('.nav-btn[data-tab="profile"] .nav-full');
  const titleText = loggedIn ? t.nav_profile_view : t.nav_profile;
  if (navFull) navFull.textContent = titleText;
  $('h-profile').textContent = titleText;

  if (!loggedIn) return;
  $('view-id').textContent = `${t.farmer_id}: ${farmer.id}`;
  $('view-name').textContent = farmer.name;
  $('view-tehsil').textContent = tTehsil(farmer.tehsil);
  $('view-soil').textContent = tSoil(farmer.soil_type);
  $('view-water').textContent = tLevel(farmer.water_availability);
  $('view-area').textContent = `${farmer.land_area_acres} ${t.acres}`;
}

function logoutProfile() {
  storeRemove(KEYS.id);
  state.farmer = null;
  state.weather = null;
  state.advisory = null;
  $('profile-form').reset();
  $('login-form').reset();
  $('profile-status').textContent = '';
  $('login-status').textContent = '';
  $('whatsapp-btn').hidden = true;
  $('verdict-banner').hidden = true;
  renderProfileView(null);
}

async function loginProfile(evt) {
  evt.preventDefault();
  const name = $('login-name').value.trim();
  const tehsil = $('login-tehsil').value;
  if (name.length < 2 || !TEHSILS.includes(tehsil)) {
    $('login-status').textContent = 'Enter your registered name and select your tehsil.';
    return;
  }

  $('login-status').textContent = T().loading;
  try {
    const farmer = await api('/api/farmer/login', {
      method: 'POST',
      body: JSON.stringify({ name, tehsil }),
    });
    state.farmer = farmer;
    state.weather = null;
    state.advisory = null;
    storeSet(KEYS.id, String(farmer.id));
    $('login-status').textContent = '';
    renderProfileView(farmer);
  } catch (err) {
    $('login-status').textContent = `Login failed: ${err.message}`;
  }
}

async function saveProfile(evt) {
  evt.preventDefault();
  const payload = readForm();
  const errors = validate(payload);
  showErrors(errors);
  if (Object.keys(errors).length) {
    $('profile-status').textContent = '';
    return;
  }

  $('profile-status').textContent = T().loading;
  try {
    const saved = await api('/api/farmer', { method: 'POST', body: JSON.stringify(payload) });
    state.farmer = saved;
    state.weather = null;
    state.advisory = null;
    storeSet(KEYS.id, String(saved.id));
    $('profile-status').textContent = '';
    renderProfileView(saved);
  } catch (err) {
    $('profile-status').textContent = `Could not save profile: ${err.message}`;
  }
}

async function loadProfile() {
  const id = storeGet(KEYS.id);
  if (!id) {
    renderProfileView(null);
    return;
  }
  try {
    const farmer = await api(`/api/farmer/${encodeURIComponent(id)}`);
    state.farmer = farmer;
    renderProfileView(farmer);
  } catch {
    storeRemove(KEYS.id);
    renderProfileView(null);
  }
}

/* ---------- Tab 2: Weather, Risk & Scenario Simulation ---------- */
function setRisk(id, risk) {
  const el = $(id);
  const cls = { Low: 'low', Medium: 'mod', High: 'high' }[risk?.level] ?? 'low';
  el.classList.remove('low', 'mod', 'high');
  el.classList.add(cls);
  el.querySelector('strong').textContent = tLevel(risk?.level);
  el.querySelector('.hint').textContent = tRiskReason(risk?.reason);
}

function applyRisks(risks) {
  if (!risks) return;
  state.risks = risks;
  setRisk('risk-drought', risks.drought_risk);
  setRisk('risk-heat', risks.heat_risk);
  setRisk('risk-rain', risks.excess_rain_risk);
}

async function loadWeather() {
  const tehsil = activeTehsil();
  if (state.weather?.tehsil === tehsil) {
    updateSimulation();
    renderHistory();
    return;
  }
  const msg = T().loading;
  $('m-temp').textContent = msg;
  $('m-rain').textContent = msg;
  $('m-hum').textContent = msg;
  try {
    state.weather = await api(`/api/weather/${encodeURIComponent(tehsil)}`);
    updateSimulation();
    renderHistory();
  } catch (err) {
    $('m-temp').textContent = 'Error';
    $('m-rain').textContent = 'Error';
    $('m-hum').textContent = err.message;
  }
}

function updateSimulation() {
  const dt = +$('temp-slider').value;
  const dr = +$('rain-slider').value;
  const mult = +(1 + dr / 100).toFixed(2);
  $('temp-val').textContent = `${dt > 0 ? '+' : ''}${dt}°C`;
  $('rain-val').textContent = `${dr > 0 ? '+' : ''}${dr}%`;

  const w = state.weather;
  if (!w) return;

  const rain7 = w.daily_forecast.slice(0, 7).reduce((sum, d) => sum + Math.max(0, d.rain_mm * mult), 0);
  $('m-temp').textContent = `${(w.current.temp + dt).toFixed(1)}°C`;
  $('m-rain').textContent = `${rain7.toFixed(1)} mm`;
  $('m-hum').textContent = `${w.current.humidity}%`;

  renderForecast(dt, mult);

  clearTimeout(state.simTimer);
  if (dt === 0 && dr === 0) {
    applyRisks(w.risks);
    return;
  }
  state.simTimer = setTimeout(async () => {
    try {
      const res = await api('/api/risk-scenario', {
        method: 'POST',
        body: JSON.stringify({ tehsil: w.tehsil, temp_offset: dt, rain_multiplier: mult }),
      });
      applyRisks(res.risks);
    } catch { /* keep previous risk display on transient error */ }
  }, 150);
}

function renderForecast(dt, mult) {
  if (!window.Chart || !state.weather || !$('weather').classList.contains('active')) return;
  const daily = state.weather.daily_forecast;
  const labels = daily.map((d) => d.date.slice(5));
  const max = daily.map((d) => +(d.temp_max + dt).toFixed(1));
  const min = daily.map((d) => +(d.temp_min + dt).toFixed(1));
  const rain = daily.map((d) => +Math.max(0, d.rain_mm * mult).toFixed(1));

  if (charts.forecast) {
    charts.forecast.data.labels = labels;
    const ds = charts.forecast.data.datasets;
    ds[0].data = max;
    ds[1].data = min;
    ds[2].data = rain;
    charts.forecast.update();
    return;
  }
  charts.forecast = new Chart($('forecast-chart'), {
    type: 'bar',
    data: {
      labels,
      datasets: [
        { type: 'line', label: 'Max °C', data: max, borderColor: '#B5532A', backgroundColor: '#B5532A', tension: 0.3, yAxisID: 'y' },
        { type: 'line', label: 'Min °C', data: min, borderColor: '#123524', backgroundColor: '#123524', tension: 0.3, yAxisID: 'y' },
        { type: 'bar', label: 'Rain (mm)', data: rain, backgroundColor: 'rgba(172,214,76,0.85)', yAxisID: 'y1' },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        y: { title: { display: true, text: '°C' } },
        y1: { position: 'right', beginAtZero: true, grid: { drawOnChartArea: false }, title: { display: true, text: 'mm' } },
      },
    },
  });
}

function renderHistory() {
  if (!window.Chart || !state.weather) return;
  const hist = state.weather.historical_monthly;
  const labels = hist.map((m) => m.month);
  const rain = hist.map((m) => m.avg_rainfall_mm);

  if (charts.history) {
    charts.history.data.labels = labels;
    charts.history.data.datasets[0].data = rain;
    charts.history.update();
    return;
  }
  charts.history = new Chart($('history-chart'), {
    type: 'bar',
    data: {
      labels,
      datasets: [{ label: 'Historical avg rainfall (mm)', data: rain, backgroundColor: '#123524' }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: { y: { beginAtZero: true, title: { display: true, text: 'mm' } } },
    },
  });
}

/* ---------- Tab 3: Crop Suitability & WhatsApp Share ---------- */
function fitTier(rec) {
  const t = T();
  if (rec.water_fit === 'Water Deficit') return ['fair', t.water_deficit];
  return rec.match_percent >= 25 ? ['excellent', t.good_fit] : ['good', t.good_fit];
}

function renderAdvisoryCards(advisory) {
  const t = T();
  const { farmer, recommendations, verdict } = advisory;

  $('crops-note').textContent = state.lang === 'mr'
    ? `${farmer.name} (${tTehsil(farmer.tehsil)}, ${tSoil(farmer.soil_type)}, ${tLevel(farmer.water_availability)} पाणी) यांच्यासाठी शिफारस केलेली पिके.`
    : `Top ML recommendations for ${farmer.name} (${farmer.tehsil}, ${farmer.soil_type} soil, ${farmer.water_availability} water).`;

  const vBanner = $('verdict-banner');
  if (verdict && verdict.status) {
    const vCls = verdict.status === 'AVOID' ? 'avoid' : verdict.status === 'WAIT' ? 'wait' : '';
    vBanner.className = `verdict-banner ${vCls}`.trim();
    vBanner.innerHTML = `<strong>${t.verdict[verdict.status] || verdict.status}:</strong> ${verdict[state.lang] || verdict.en || ''}`;
    vBanner.hidden = false;
  } else {
    vBanner.hidden = true;
  }

  $('whatsapp-btn').hidden = !recommendations.length;

  $('crop-list').innerHTML = recommendations.map((r, i) => {
    const [tierCls, tierLabel] = fitTier(r);
    const cropName = tCrop(r.key || r.crop, r.crop);
    const topBadge = i === 0 ? `<span class="top-badge">${t.top_match}</span>` : '';
    return `
      <article class="card">
        ${topBadge}
        <div class="crop-head">
          <span class="tile"><svg class="ico" aria-hidden="true"><use href="#i-sprout"/></svg></span>
          <h3>${cropName}</h3>
          <span class="rank">${t.rank} ${i + 1}</span>
        </div>
        <div class="pct-row">
          <span class="pct">${r.match_percent}% ${t.match}</span>
          <span class="fit fit-${tierCls}">${tierLabel}</span>
        </div>
        <div class="bar" role="progressbar" aria-label="${cropName}" aria-valuenow="${r.match_percent}" aria-valuemin="0" aria-valuemax="100">
          <div class="fill" style="width:${r.match_percent}%"></div>
        </div>
        <dl>
          <dt>${t.th_water}</dt><dd>${tLevel(r.water_need)}</dd>
          <dt>${t.th_season}</dt><dd>${tSeason(r.season)} (${tWindow(r.sowing_window)})</dd>
          <dt>${t.th_duration}</dt><dd>${r.duration_days} ${t.days}</dd>
        </dl>
        <p class="reason">${t.farm_water}: ${tLevel(farmer.water_availability)} · ${t.status}: ${tierLabel}</p>
      </article>`;
  }).join('');
}

async function renderCrops() {
  const id = state.farmer?.id || storeGet(KEYS.id);
  if (!id) {
    $('crops-note').textContent = T().err_save_first;
    $('crop-list').innerHTML = '';
    $('whatsapp-btn').hidden = true;
    $('verdict-banner').hidden = true;
    return;
  }

  $('crops-note').textContent = T().fetching_recs;
  try {
    const data = await api(`/api/suitability/${encodeURIComponent(id)}`);
    state.advisory = data;
    renderAdvisoryCards(data);
  } catch (err) {
    $('crops-note').textContent = `Could not load recommendations: ${err.message}`;
    $('crop-list').innerHTML = '';
    $('whatsapp-btn').hidden = true;
  }
}

function shareOnWhatsApp() {
  const adv = state.advisory;
  if (!adv || !adv.recommendations?.length) return;

  const t = T();
  const topCrops = adv.recommendations
    .slice(0, 2)
    .map((c) => `${tCrop(c.key || c.crop, c.crop)} (${c.match_percent}%)`)
    .join(', ');

  const verdictLine = adv.verdict?.status
    ? `\n${state.lang === 'mr' ? 'निर्णय' : 'Verdict'}: ${t.verdict[adv.verdict.status] || adv.verdict.status} — ${adv.verdict[state.lang] || adv.verdict.en || ''}`
    : '';

  const msg = state.lang === 'mr'
    ? `🌱 नागपूर स्मार्ट कृषी सल्ला (${tTehsil(adv.farmer.tehsil)})${verdictLine}\nयोग्य पिके: ${topCrops}`
    : `🌱 Nagpur Smart Agri Advisory (${adv.farmer.tehsil})${verdictLine}\nTop Crops: ${topCrops}`;

  window.open(`https://wa.me/?text=${encodeURIComponent(msg)}`, '_blank', 'noopener');
}

/* ---------- Tab 4: Compare Crops ---------- */
function updateCheckLabels() {
  document.querySelectorAll('#crop-checks label').forEach((lbl) => {
    const input = lbl.querySelector('input');
    const span = lbl.querySelector('span');
    if (input && span) span.textContent = tCrop(input.value, input.value);
  });
}

async function buildChecks() {
  try {
    const { all_available } = await api('/api/compare?crops=cotton');
    state.allCrops = all_available;
    $('crop-checks').innerHTML = all_available.map((key) =>
      `<label><input type="checkbox" value="${key}"><span>${tCrop(key, key.charAt(0).toUpperCase() + key.slice(1))}</span></label>`
    ).join('');
    $('crop-checks').addEventListener('change', onCompareChange);
  } catch (err) {
    $('compare-msg').textContent = `Could not load crops list: ${err.message}`;
  }
}

const selectedCrops = () => [...document.querySelectorAll('#crop-checks input:checked')].map((el) => el.value);

function onCompareChange(evt) {
  if (selectedCrops().length > 3) {
    evt.target.checked = false;
    $('compare-msg').textContent = T().compare_max;
    return;
  }
  renderCompare();
}

async function renderCompare() {
  const t = T();
  const keys = selectedCrops();
  const ready = keys.length >= 2;
  $('compare-result').hidden = !ready;
  $('compare-msg').textContent = ready ? '' : t.compare_min;
  if (!ready) return;

  try {
    const { crops } = await api(`/api/compare?${new URLSearchParams({ crops: keys.join(',') })}`);

    $('compare-body').innerHTML = crops.map((c) =>
      `<tr><td>${tCrop(c.key || c.crop, c.crop)}</td><td>${tWindow(c.sowing_window)}</td><td>${c.duration_days} ${t.days}</td><td>${tLevel(c.water_need)}</td><td>${tSeason(c.season)}</td></tr>`
    ).join('');

    if (!window.Chart) return;
    const labels = crops.map((c) => tCrop(c.key || c.crop, c.crop));
    const data = crops.map((c) => c.duration_days);
    if (charts.compare) {
      charts.compare.data.labels = labels;
      charts.compare.data.datasets[0].data = data;
      charts.compare.update();
      return;
    }
    charts.compare = new Chart($('compare-chart'), {
      type: 'bar',
      data: { labels, datasets: [{ label: t.chart_duration, data, backgroundColor: ['#123524', '#1F9D63', '#C9E86A'] }] },
      options: { indexAxis: 'y', responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { x: { beginAtZero: true } } },
    });
  } catch (err) {
    $('compare-msg').textContent = `Could not compare crops: ${err.message}`;
  }
}

/* ---------- Init ---------- */
async function init() {
  fillSelect('tehsil', TEHSILS, tTehsil);
  fillSelect('login-tehsil', TEHSILS, tTehsil);
  fillSelect('soil', SOILS, tSoil);
  fillSelect('water', WATER, tLevel);
  $('lang-btn').addEventListener('click', toggleLanguage);
  $('whatsapp-btn').addEventListener('click', shareOnWhatsApp);
  document.querySelectorAll('.nav-btn').forEach((b) => b.addEventListener('click', () => showTab(b.dataset.tab)));
  $('profile-form').addEventListener('submit', saveProfile);
  $('login-form').addEventListener('submit', loginProfile);
  $('logout-btn').addEventListener('click', logoutProfile);
  $('temp-slider').addEventListener('input', updateSimulation);
  $('rain-slider').addEventListener('input', updateSimulation);
  applyLanguage();
  await Promise.all([loadProfile(), buildChecks()]);
}

init();
