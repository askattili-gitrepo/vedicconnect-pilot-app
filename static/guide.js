/* First-visit accessible walkthrough for Dharma-Setu. */
(function () {
  const key = 'dharmasetu.guide.completed';
  const languageKey = 'vedicconnect.language';
  const copy = {
    en: {
      title: 'Welcome! Let me show you around.',
      intro: 'I am Vedic Sahayak. I can guide you through Dharma-Setu, one simple step at a time.',
      steps: [
        ['Talk to Vedic Sahayak', 'Tap this large button to ask a question. You can speak or type. You decide when to turn on the microphone.', '#openSahayak'],
        ['Explore the three experiences', 'Choose For families for puja and ceremony guidance, For purohits to explore community services, or Listen and learn for stories and teachings.', '.cards'],
        ['Join the community', 'Use the registration section to request founding-community access. Your request is reviewed before membership is activated.', '#foundingRegistration'],
        ['Choose how you want to use the app', 'You can use your keyboard, screen reader, device voice controls, or the buttons on screen. You can make text larger using your browser zoom.', '#guideReplay'],
        ['Get help whenever you need it', 'Use the Need help? Guide button to see these steps again. You can also open Vedic Sahayak at any time.', '#companionDock']
      ],
      next: 'Next', back: 'Back', start: 'Finish guide', skip: 'Skip guide', speak: 'Read this step aloud', close: 'Close guide',
      replay: 'Need help? Guide', step: 'Step', of: 'of',
      finished: 'You are all set. Welcome to Dharma-Setu!'
    },
    te: {
      title: 'స్వాగతం! యాప్‌ను ఎలా ఉపయోగించాలో చూపిస్తాను.',
      intro: 'నేను వేదిక్ సహాయక్. ధర్మసేతును ఒక్కో సులభమైన దశలో పరిచయం చేస్తాను.',
      steps: [
        ['వేదిక్ సహాయక్‌తో మాట్లాడండి', 'ప్రశ్న అడగడానికి ఈ పెద్ద బటన్‌ను నొక్కండి. మీరు మాట్లాడవచ్చు లేదా టైప్ చేయవచ్చు. మైక్రోఫోన్‌ను ఎప్పుడు ప్రారంభించాలో మీరే నిర్ణయిస్తారు.', '#openSahayak'],
        ['మూడు అనుభవాలను చూడండి', 'పూజలు, వేడుకల మార్గదర్శకత్వానికి కుటుంబాల కోసం; పురోహితుల సేవలు, సమాజ అనుసంధానానికి పురోహితుల కోసం; కథలు, బోధనలకు వినండి మరియు నేర్చుకోండి ఎంపిక చేయండి.', '.cards'],
        ['సమాజంలో చేరండి', 'ప్రారంభ సభ్యత్వం కోసం నమోదు విభాగాన్ని ఉపయోగించండి. సభ్యత్వం ప్రారంభించే ముందు మీ అభ్యర్థన పరిశీలించబడుతుంది.', '#foundingRegistration'],
        ['మీకు అనుకూలమైన విధంగా ఉపయోగించండి', 'కీబోర్డ్, స్క్రీన్ రీడర్, పరికర వాయిస్ నియంత్రణలు లేదా తెరపై ఉన్న బటన్లను ఉపయోగించవచ్చు. బ్రౌజర్ జూమ్‌తో అక్షరాలను పెద్దగా చేసుకోవచ్చు.', '#guideReplay'],
        ['అవసరమైనప్పుడు సహాయం పొందండి', 'ఈ దశలను మళ్లీ చూడటానికి “సహాయం కావాలా? మార్గదర్శి” బటన్‌ను ఉపయోగించండి. వేదిక్ సహాయక్‌ను ఎప్పుడైనా తెరవవచ్చు.', '#companionDock']
      ],
      next: 'తర్వాత', back: 'వెనుకకు', start: 'మార్గదర్శిని ముగించండి', skip: 'వదిలేయండి', speak: 'ఈ దశను చదివి వినిపించండి', close: 'మూసివేయండి',
      replay: 'సహాయం కావాలా? మార్గదర్శి', step: 'దశ', of: 'లో', finished: 'అంతా సిద్ధం. ధర్మసేతుకు స్వాగతం!'
    },
    hi: {
      title: 'स्वागत है! आइए, मैं आपको ऐप का उपयोग दिखाता हूँ।',
      intro: 'मैं वेदिक सहायक हूँ। मैं आपको धर्मसेतु के उपयोग के सरल चरण बताऊँगा।',
      steps: [
        ['वेदिक सहायक से बात करें', 'प्रश्न पूछने के लिए इस बड़े बटन को दबाएँ। आप बोल सकते हैं या लिख सकते हैं। माइक्रोफ़ोन कब चालू करना है, यह आप तय करते हैं।', '#openSahayak'],
        ['तीन अनुभवों को देखें', 'पूजा और समारोह मार्गदर्शन के लिए परिवारों के लिए, पुरोहित सेवाओं और समुदाय के लिए पुरोहितों के लिए, या कथाओं और शिक्षाओं के लिए सुनें और सीखें चुनें।', '.cards'],
        ['समुदाय से जुड़ें', 'संस्थापक समुदाय की सदस्यता का अनुरोध करने के लिए पंजीकरण अनुभाग का उपयोग करें। सदस्यता सक्रिय होने से पहले आपके अनुरोध की समीक्षा होगी।', '#foundingRegistration'],
        ['अपनी सुविधा के अनुसार ऐप चलाएँ', 'आप कीबोर्ड, स्क्रीन रीडर, डिवाइस वॉइस कंट्रोल या स्क्रीन पर दिए बटनों का उपयोग कर सकते हैं। ब्राउज़र ज़ूम से अक्षर बड़े कर सकते हैं।', '#guideReplay'],
        ['ज़रूरत पड़ने पर फिर मदद लें', 'इन चरणों को दोबारा देखने के लिए “मदद चाहिए? मार्गदर्शिका” बटन दबाएँ। आप कभी भी वेदिक सहायक खोल सकते हैं।', '#companionDock']
      ],
      next: 'आगे', back: 'पीछे', start: 'मार्गदर्शिका समाप्त करें', skip: 'छोड़ें', speak: 'यह चरण सुनें', close: 'बंद करें',
      replay: 'मदद चाहिए? मार्गदर्शिका', step: 'चरण', of: 'में', finished: 'आप तैयार हैं। धर्मसेतु में आपका स्वागत है!'
    }
  };
  let current = 0, lang = 'en', panel, title, body, counter, nextButton, backButton, speakButton, spotlight;
  function language() { return localStorage.getItem(languageKey) || 'en'; }
  function stopSpeech() { if ('speechSynthesis' in window) window.speechSynthesis.cancel(); }
  function render() {
    const d = copy[lang] || copy.en, item = d.steps[current];
    title.textContent = d.title;
    document.getElementById('guideReplay').textContent = d.replay;
    body.replaceChildren();
    const intro = document.createElement('p'); intro.textContent = d.intro; body.append(intro);
    const heading = document.createElement('h3'); heading.textContent = item[0]; body.append(heading);
    const detail = document.createElement('p'); detail.textContent = item[1]; body.append(detail);
    counter.textContent = d.step + ' ' + (current + 1) + ' ' + d.of + ' ' + d.steps.length;
    highlight(item[2]);
    backButton.textContent = d.back; backButton.disabled = current === 0;
    nextButton.textContent = current === d.steps.length - 1 ? d.start : d.next;
    speakButton.textContent = d.speak;
    panel.querySelector('[data-guide-skip]').textContent = d.skip;
    panel.querySelector('[data-guide-close]').setAttribute('aria-label', d.close);
  }
  function highlight(selector) {
    const target = selector ? document.querySelector(selector) : null;
    if (!spotlight || !target) { if (spotlight) spotlight.hidden = true; return; }
    target.scrollIntoView({ behavior: 'auto', block: 'center' });
    const rect = target.getBoundingClientRect();
    spotlight.hidden = false;
    spotlight.style.top = Math.max(6, rect.top - 7) + 'px';
    spotlight.style.left = Math.max(6, rect.left - 7) + 'px';
    spotlight.style.width = Math.min(window.innerWidth - 12, rect.width + 14) + 'px';
    spotlight.style.height = Math.min(window.innerHeight - 12, rect.height + 14) + 'px';
  }
  function finish() {
    stopSpeech(); panel.hidden = true; if (spotlight) spotlight.hidden = true;
    localStorage.setItem(key, 'yes');
    document.getElementById('guideReplay').focus();
  }
  function open() {
    lang = language(); current = 0; render(); panel.hidden = false;
    panel.querySelector('[data-guide-close]').focus();
  }
  function build() {
    const style = document.createElement('style');
    style.textContent = '.guide-spotlight{position:fixed;z-index:81;border:4px solid #e0ad5c;border-radius:16px;box-shadow:0 0 0 5px #fff,0 0 18px 6px #e0ad5c;pointer-events:none}.guide-spotlight[hidden]{display:none}.guide-dharma-quote{padding:12px 14px;margin:8px 0 14px;border-left:4px solid #e0ad5c;background:#f4ecdc;border-radius:10px;display:grid;gap:3px}.guide-dharma-quote strong{font-size:20px;color:#24334f}.guide-dharma-quote span{font-size:14px;color:#51452f}.guide-overlay{position:fixed;inset:0;z-index:80;background:#101827d9;display:grid;place-items:center;padding:16px}.guide-overlay[hidden]{display:none}.guide-panel{width:min(100%,620px);max-height:92vh;overflow:auto;background:#fffaf1;color:#252b36;border:2px solid #e0ad5c;border-radius:22px;padding:22px;box-shadow:0 20px 70px #0007}.guide-top{display:flex;justify-content:space-between;align-items:center;font-size:28px;color:#24334f}.guide-close{width:48px;height:48px;border-radius:50%;border:1px solid #c9cdd4;background:#fff;font-size:26px}.guide-panel h2{color:#24334f;font-size:clamp(22px,4vw,28px);margin:10px 0}.guide-body{font-size:18px;line-height:1.65}.guide-body h3{font-size:20px;margin:18px 0 5px}.guide-counter{color:#596273;font-weight:650}.guide-actions{display:flex;flex-wrap:wrap;gap:9px}.guide-actions button,.guide-replay{min-height:48px;padding:11px 15px;border:1px solid #aeb7c4;border-radius:12px;background:#fff;color:#24334f;font-weight:700}.guide-actions .guide-primary{background:#24334f;color:#fff;border-color:#24334f}.guide-actions button:focus-visible,.guide-close:focus-visible,.guide-replay:focus-visible{outline:3px solid #075fcc;outline-offset:3px}.guide-replay{position:fixed;left:12px;bottom:max(14px,env(safe-area-inset-bottom));z-index:16;box-shadow:0 4px 16px #17243b30;background:#fffaf1}@media(prefers-reduced-motion:reduce){.guide-overlay *{scroll-behavior:auto!important;animation:none!important;transition:none!important}}';
    document.head.append(style);
    panel = document.createElement('section');
    panel.id = 'dharmasetuGuide'; panel.className = 'guide-overlay'; panel.hidden = true;
    panel.setAttribute('role', 'dialog'); panel.setAttribute('aria-modal', 'true'); panel.setAttribute('aria-labelledby', 'guideTitle');
    spotlight = document.createElement('div'); spotlight.className = 'guide-spotlight'; spotlight.hidden = true; spotlight.setAttribute('aria-hidden', 'true'); document.body.append(spotlight);
    panel.innerHTML = '<div class="guide-panel"><div class="guide-dharma-quote"><strong>धर्मो रक्षति रक्षितः</strong><span>Dharma protects those who protect it.</span></div><div class="guide-top"><span aria-hidden="true">ॐ</span><button type="button" data-guide-close class="guide-close">×</button></div><h2 id="guideTitle"></h2><div class="guide-body" data-guide-body></div><p class="guide-counter" data-guide-counter aria-live="polite"></p><div class="guide-actions"><button type="button" data-guide-skip></button><button type="button" data-guide-back></button><button type="button" data-guide-speak></button><button type="button" data-guide-next class="guide-primary"></button></div></div>';
    document.body.append(panel);
    title = panel.querySelector('#guideTitle'); body = panel.querySelector('[data-guide-body]'); counter = panel.querySelector('[data-guide-counter]');
    nextButton = panel.querySelector('[data-guide-next]'); backButton = panel.querySelector('[data-guide-back]'); speakButton = panel.querySelector('[data-guide-speak]');
    panel.querySelector('[data-guide-close]').addEventListener('click', finish);
    panel.querySelector('[data-guide-skip]').addEventListener('click', finish);
    backButton.addEventListener('click', () => { if (current > 0) { current--; render(); } });
    nextButton.addEventListener('click', () => { if (current === copy[lang].steps.length - 1) finish(); else { current++; render(); } });
    speakButton.addEventListener('click', () => {
      stopSpeech();
      if (!('speechSynthesis' in window)) return;
      const item = copy[lang].steps[current];
      const utterance = new SpeechSynthesisUtterance(item[0] + '. ' + item[1]);
      utterance.lang = lang === 'te' ? 'te-IN' : lang === 'hi' ? 'hi-IN' : 'en-IN';
      window.speechSynthesis.speak(utterance);
    });
    const replay = document.createElement('button'); replay.type = 'button'; replay.id = 'guideReplay'; replay.className = 'guide-replay'; replay.textContent = copy.en.replay;
    replay.addEventListener('click', open); document.body.append(replay);
    document.addEventListener('keydown', e => { if (!panel.hidden && e.key === 'Escape') finish(); });
  }
  function maybeShow() { if (localStorage.getItem(key) !== 'yes') open(); }
  function init() {
    build();
    document.querySelectorAll('[data-app-language]').forEach(button => button.addEventListener('click', () => setTimeout(maybeShow, 80)));
    const saved = language();
    if (localStorage.getItem(languageKey) && localStorage.getItem(key) !== 'yes') setTimeout(maybeShow, 350);
    window.addEventListener('storage', e => { if (e.key === languageKey) { lang = language(); if (!panel.hidden) render(); } });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();