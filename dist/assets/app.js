(function () {
  'use strict';
  var Q = window.QUESTIONS || [], S = window.SUBJECTS || [];
  var KEY = 'pd_progress_v1', LETTERS = 'ABCD';
  var KIND_LABELS = {
    conceptual: 'Conceptual',
    scenario: 'Scenario-based',
    comparison: 'Comparison',
    calculation: 'Calculation',
    debugging: 'Debugging',
    'code-logic': 'Code & logic',
    visual: 'Visual interpretation',
    unclassified: 'Unclassified',
    other: 'Other'
  };
  var KIND_ORDER = ['conceptual', 'scenario', 'comparison', 'calculation', 'debugging', 'code-logic', 'visual', 'unclassified', 'other'];
  var subj = {}; S.forEach(function (s) { subj[s.slug] = s; });
  function kindLabel(kind) { return KIND_LABELS[kind] || KIND_LABELS.unclassified; }

  function load() { try { return JSON.parse(localStorage.getItem(KEY)) || { a: {} }; } catch (e) { return { a: {} }; } }
  function save(p) { try { localStorage.setItem(KEY, JSON.stringify(p)); } catch (e) {} }
  function record(q, ok) { var p = load(); p.a[q.id] = { c: ok ? 1 : 0, t: Date.now() }; save(p); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function shuffle(a) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function $(id) { return document.getElementById(id); }
  function pct(n, d) { return d ? Math.round(n * 100 / d) : 0; }

  /* Render one question into host. cb(ok) fires once after the person answers. */
  function renderQuestion(host, q, cb) {
    var html = '<p class="q">' + esc(q.q) + '</p><div class="options">';
    q.o.forEach(function (o, i) {
      html += '<button type="button" class="opt" data-i="' + i + '"><b>' + LETTERS[i] + '</b><span>' + esc(o) + '</span></button>';
    });
    host.innerHTML = html + '</div><div class="fb" aria-live="polite"></div>';
    var btns = host.querySelectorAll('.opt');
    Array.prototype.forEach.call(btns, function (b) {
      b.addEventListener('click', function () {
        var pick = +b.getAttribute('data-i'), ok = pick === q.a;
        Array.prototype.forEach.call(btns, function (x, i) {
          x.disabled = true;
          if (i === q.a) x.classList.add('good');
          else if (i === pick) x.classList.add('bad');
        });
        record(q, ok);
        host.querySelector('.fb').innerHTML = '<div class="expl"><p class="expl-result"><b>' +
          (ok ? 'Correct.' : 'Not quite. The answer is ' + LETTERS[q.a] + '.') +
          '</b></p><div class="expl-text">' + (q.eh || '<p>' + esc(q.e) + '</p>') + '</div></div>';
        if (cb) cb(ok);
      });
    });
  }

  /* ---------- Home: subject preview ---------- */
  var areaList = document.querySelector('.arealist');
  var subjectCard = $('subject-preview');
  if (areaList && subjectCard) {
    function renderSubject(s) {
      var topics = s.topics || [];
      var tags = topics.slice(0, 6).map(function (topic) {
        return '<span>' + esc(topic) + '</span>';
      }).join('');
      if (topics.length > 6) tags += '<span class="topic-more">+' + (topics.length - 6) + ' more</span>';
      if (!tags) tags = '<span class="topic-more">No topics listed</span>';
      var full = s.full && s.full !== s.name ? esc(s.full) : 'Practice questions from this area.';
      var questionCount = Q.filter(function (q) { return q.s === s.slug; }).length;
      var topicLabel = topics.length + ' topic' + (topics.length === 1 ? '' : 's') + ' · ' +
        questionCount + ' practice question' + (questionCount === 1 ? '' : 's');
      var slug = encodeURIComponent(s.slug);
      subjectCard.innerHTML =
        '<div class="subject-preview-metric"><strong>' + esc(s.weight) + '</strong><span>%<small>of the paper</small></span></div>' +
        '<h3>' + esc(s.name) + '</h3><p class="subject-full">' + full + '</p>' +
        '<p class="subject-topic-label">' + topicLabel + '</p>' +
        '<div class="subject-topic-tags">' + tags + '</div>' +
        '<div class="subject-preview-actions"><a class="subject-practice" href="/practice/?subject=' + slug + '">Practise ' + esc(s.name) +
        ' <span aria-hidden="true">→</span></a><a class="subject-all-topics" href="/subjects/' + slug + '/">All topics</a></div>';
    }

    areaList.addEventListener('click', function (e) {
      var link = e.target.closest('a[data-subject]');
      if (!link || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      var selected = subj[link.getAttribute('data-subject')];
      if (!selected) return;
      e.preventDefault();
      Array.prototype.forEach.call(areaList.querySelectorAll('a[data-subject]'), function (item) {
        item.removeAttribute('aria-current');
      });
      link.setAttribute('aria-current', 'true');
      renderSubject(selected);
    });
  }

  /* ---------- Home: interactive weight chart ---------- */
  var weightChart = document.querySelector('.weight-chart');
  var weightSummary = document.querySelector('.weighted-foot');
  if (weightChart && weightSummary) {
    weightChart.addEventListener('click', function (e) {
      var button = e.target.closest('button[data-weight-subject]');
      if (!button) return;
      var selected = subj[button.getAttribute('data-weight-subject')];
      if (!selected) return;
      Array.prototype.forEach.call(weightChart.querySelectorAll('button[data-weight-subject]'), function (item) {
        var active = item === button;
        item.classList.toggle('is-focus', active);
        item.setAttribute('aria-pressed', active ? 'true' : 'false');
      });
      weightSummary.querySelector('span').textContent = selected.name;
      weightSummary.querySelector('b').textContent = selected.weight + '%';
    });
  }

  /* ---------- Syllabus: selected area ---------- */
  var syllabusPage = document.querySelector('.syl-page');
  var syllabusList = document.querySelector('.syl-contents');
  var syllabusCard = $('syl-card');
  if (syllabusPage && syllabusList && syllabusCard) {
    var maxWeight = S.reduce(function (max, s) { return Math.max(max, +s.weight || 0); }, 0);
    function renderSyllabus(s, index) {
      var topics = s.topics || [];
      var topicHtml = topics.map(function (topic, i) {
        return '<li><span>' + ('0' + (i + 1)).slice(-2) + '</span>' + esc(topic) + '</li>';
      }).join('');
      if (!topicHtml) topicHtml = '<li class="syl-topic-empty">No topics are listed for this area.</li>';
      var subtitle = topics.length + ' outline topics';
      if (s.full && s.full !== s.name) subtitle += ' · ' + esc(s.full);
      var courses = (s.vu_courses || []).map(esc).join(', ');
      var weight = +s.weight || 0;
      var slug = encodeURIComponent(s.slug);
      syllabusCard.innerHTML =
        '<article class="syl-card"><header class="syl-card-head"><div class="syl-card-title">' +
        '<span class="syl-card-number">' + ('0' + index).slice(-2) + '</span><div><h2>' + esc(s.name) +
        '</h2><p>' + subtitle + '</p></div></div><div class="syl-card-weight"><strong>' + weight +
        '<small>%</small></strong><span>of the paper</span><i><b style="width:' +
        (maxWeight ? Math.round(weight * 100 / maxWeight) : 0) + '%"></b></i></div></header>' +
        '<div class="syl-card-meta"><span>' + esc(s.estimated_mcqs) + ' estimated MCQs</span><span>Exam priority: ' +
        esc(s.priority) + '</span><span>VU courses: ' + courses + '</span></div>' +
        '<aside class="syl-study-focus"><b>Study focus</b><p>' + esc(s.study_focus) + '</p></aside>' +
        '<div class="syl-card-topics"><h3>Topics</h3><ol>' + topicHtml + '</ol></div>' +
        '<footer class="syl-card-footer"><a class="btn" href="/practice/?subject=' + slug +
        '">Practise ' + esc(s.name) + ' <span aria-hidden="true">→</span></a>' +
        '<a href="/subjects/' + slug + '/">Questions and details</a></footer></article>';
    }

    syllabusPage.addEventListener('click', function (e) {
      var control = e.target.closest('[data-syllabus]');
      if (!control || !syllabusPage.contains(control)) return;
      var isLink = control.matches('a[data-syllabus]');
      var isWeightButton = control.matches('button.syl-weight-block[data-syllabus]');
      if (!isLink && !isWeightButton) return;
      if (isLink && (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey)) return;
      var selected = subj[control.getAttribute('data-syllabus')];
      if (!selected) return;
      if (isLink) e.preventDefault();
      Array.prototype.forEach.call(syllabusList.querySelectorAll('a[data-syllabus]'), function (item) {
        if (item.getAttribute('data-syllabus') === selected.slug) {
          item.setAttribute('aria-current', 'true');
        } else {
          item.removeAttribute('aria-current');
        }
      });
      Array.prototype.forEach.call(syllabusPage.querySelectorAll('button.syl-weight-block[data-syllabus]'), function (item) {
        item.setAttribute('aria-pressed', item.getAttribute('data-syllabus') === selected.slug ? 'true' : 'false');
      });
      renderSyllabus(selected, S.indexOf(selected) + 1);
      if (isWeightButton) {
        syllabusCard.scrollIntoView({ block: 'start' });
        syllabusCard.focus({ preventScroll: true });
      }
    });
  }

  /* ---------- Home: try one now ---------- */
  var tryHost = $('tryq');
  if (tryHost && Q.length) {
    var deck = shuffle(Q.filter(function (q) { return q.id !== 'nsct-2027-50'; })).slice(0, 10), di = 0;
    (function show() {
      var q = deck[di];
      tryHost.innerHTML = '<div class="try-head"><span class="try-label"><i></i>Try one now</span><span class="try-count">' + (di + 1) + ' / ' + deck.length + '</span></div>' +
        '<div class="try-progress"><i style="width:' + pct(di + 1, deck.length) + '%"></i></div>' +
        '<div class="meta"><span><i class="subject-dot"></i>' + esc(subj[q.s].name) + '</span><span>' + esc(kindLabel(q.kind)) + '</span></div><div id="tq"></div>' +
        '<div class="row"><small class="muted">Every answer comes with an explanation.</small>' +
        '<button type="button" class="linkbtn" id="tskip">Skip</button></div>';
      renderQuestion($('tq'), q, function () { $('tskip').textContent = 'Next question'; });
      $('tskip').addEventListener('click', function () { di = (di + 1) % deck.length; show(); });
    })();
  }

  /* ---------- Practice ---------- */
  var pHost = $('practice-app');
  if (pHost) {
    var params = new URLSearchParams(location.search);
    var preset = params.get('subject') || 'all';
    var setup = function () {
      function initials(name) {
        var words = name.replace(/\([^)]*\)/g, '').match(/[A-Za-z0-9]+/g) || [];
        return words.length > 1 ? words.slice(0, 2).map(function (word) { return word.charAt(0); }).join('').toUpperCase() :
          (words[0] || '').slice(0, 2).toUpperCase();
      }
      var selectedPreset = S.some(function (s) { return s.slug === preset; }) ? preset : 'all';
      var subjectChoices = '<label class="practice-subject-choice practice-subject-all"><input type="radio" name="subject" value="all"' +
        (selectedPreset === 'all' ? ' checked' : '') + '><span class="practice-choice-inner"><b class="practice-subject-mark">●</b>' +
        '<span class="practice-subject-copy"><strong>All subjects</strong><small>Mock weighted like the real paper</small></span>' +
        '<i class="practice-mini-weight" aria-hidden="true"></i><b class="practice-subject-check" aria-hidden="true">✓</b></span></label>' +
        S.map(function (s) {
          return '<label class="practice-subject-choice"><input type="radio" name="subject" value="' + esc(s.slug) + '"' +
            (s.slug === selectedPreset ? ' checked' : '') + '><span class="practice-choice-inner"><b class="practice-subject-mark">' +
            esc(initials(s.name)) + '</b><span class="practice-subject-copy"><strong>' + esc(s.name) +
            '</strong></span></span></label>';
        }).join('');
      var questionKinds = KIND_ORDER.filter(function (kind) {
        return Q.some(function (q) { return q.kind === kind; });
      });
      var kinds = [{ value: 'mixed', label: 'Mixed' }].concat(questionKinds.map(function (kind) {
        return { value: kind, label: kindLabel(kind) };
      }));
      var kindChoices = kinds.map(function (item, i) {
        return '<label class="practice-segment"><input type="radio" name="kind" value="' + item.value +
          '"' + (i === 0 ? ' checked' : '') + '><span>' + esc(item.label) + '</span></label>';
      }).join('');
      var questionChoices = [10, 20, 50, 100].map(function (count, i) {
        return '<label class="practice-segment practice-count-choice"><input class="practice-count-input" type="radio" name="count" value="' +
          count + '"' + (i === 1 ? ' checked' : '') + '><span><strong>' + count +
          '</strong><small class="practice-count-time"></small></span></label>';
      }).join('');
      pHost.innerHTML = '<form class="practice-builder" id="setup"><div class="practice-options">' +
        '<fieldset class="practice-section practice-subject-section"><legend>Subject</legend>' +
        '<div class="practice-section-heading" aria-hidden="true"><span>1</span> Subject</div>' +
        '<div class="practice-subject-grid">' + subjectChoices + '</div></fieldset>' +
        '<fieldset class="practice-section practice-style-section"><legend>Question style</legend>' +
        '<div class="practice-section-heading" aria-hidden="true"><span>2</span> Question style</div>' +
        '<div class="practice-segments">' + kindChoices + '</div><p class="practice-hint" id="kind-hint"></p></fieldset>' +
        '<fieldset class="practice-section"><legend>Questions</legend>' +
        '<div class="practice-section-heading" aria-hidden="true"><span>3</span> Questions</div>' +
        '<div class="practice-segments">' + questionChoices + '</div></fieldset></div>' +
        '<aside class="practice-summary"><p class="practice-summary-label">Your set</p>' +
        '<div class="practice-summary-count"><strong id="summary-count">20</strong><span>questions</span></div>' +
        '<dl><div><dt>Subject</dt><dd id="summary-subject"></dd></div>' +
        '<div><dt>Style</dt><dd id="summary-kind"></dd></div>' +
        '<div><dt>Share of paper</dt><dd id="summary-share"></dd></div>' +
        '<div><dt>Format</dt><dd id="summary-format"></dd></div>' +
        '<div><dt>Available</dt><dd id="summary-available"></dd></div></dl>' +
        '<button class="practice-start" type="submit">Start practice <span aria-hidden="true">→</span></button>' +
        '<p class="practice-summary-note">Your progress is saved in this browser.</p></aside></form><div id="msg" aria-live="polite"></div>';

      var updateSummary = function () {
        var subject = pHost.querySelector('input[name="subject"]:checked').value;
        var kind = pHost.querySelector('input[name="kind"]:checked').value;
        var count = +pHost.querySelector('input[name="count"]:checked').value;
        var chosenSubject = subj[subject];
        var available = Q.filter(function (q) {
          return (subject === 'all' || q.s === subject) && (kind === 'mixed' || q.kind === kind);
        }).length;
        var actualCount = Math.min(count, available);
        var timed = subject === 'all' && actualCount >= 20;
        var durationFor = function (n) {
          return n >= 60 ? Math.floor(n / 60) + ':' + ('0' + (n % 60)).slice(-2) + ':00' : n + ':00';
        };
        $('summary-count').textContent = actualCount;
        $('summary-subject').textContent = chosenSubject ? chosenSubject.name : 'All subjects';
        $('summary-kind').textContent = kind === 'mixed' ? 'Mixed' : kindLabel(kind);
        $('summary-share').textContent = chosenSubject ? chosenSubject.weight + '% of the paper' : 'All ' + S.length + ' areas';
        $('summary-format').textContent = timed ? 'Weighted mock · ' + durationFor(actualCount) : 'Untimed practice';
        $('summary-available').textContent = available.toLocaleString() + ' questions';
        $('kind-hint').textContent = kind === 'mixed' ? 'All question styles, let the mix change.' :
          kindLabel(kind) + ' questions only.';
        Array.prototype.forEach.call(pHost.querySelectorAll('.practice-count-time'), function (label) {
          var requested = +label.closest('.practice-segment').querySelector('input').value;
          var availableForChoice = Math.min(requested, available);
          label.textContent = subject === 'all' && availableForChoice >= 20 ? durationFor(availableForChoice) : 'Untimed';
        });
      };
      $('setup').addEventListener('change', updateSummary);
      updateSummary();
      $('setup').addEventListener('submit', function (e) {
        e.preventDefault();
        var subject = pHost.querySelector('input[name="subject"]:checked').value;
        var kind = pHost.querySelector('input[name="kind"]:checked').value;
        var count = +pHost.querySelector('input[name="count"]:checked').value;
        var available = Q.filter(function (q) {
          return (subject === 'all' || q.s === subject) && (kind === 'mixed' || q.kind === kind);
        }).length;
        start(subject, kind, count, subject === 'all' && Math.min(count, available) >= 20 ? 'timed' : 'untimed');
      });
    };

    var buildSet = function (s, kind, n) {
      var pool = Q.filter(function (q) { return (s === 'all' || q.s === s) && (kind === 'mixed' || q.kind === kind); });
      if (s !== 'all') return shuffle(pool).slice(0, n);
      var out = [], rest = [];
      S.forEach(function (sb) {
        var p = shuffle(pool.filter(function (q) { return q.s === sb.slug; })), take = Math.round(n * sb.weight / 100);
        out = out.concat(p.slice(0, take)); rest = rest.concat(p.slice(take));
      });
      if (out.length > n) out = shuffle(out).slice(0, n);
      return out.concat(shuffle(rest).slice(0, n - out.length));
    };

    var start = function (s, kind, n, mode) {
      var set = shuffle(buildSet(s, kind, n));
      if (!set.length) { $('msg').innerHTML = '<p class="note">No questions match these choices yet. Try another question style or subject.</p>'; return; }
      var i = 0, score = 0, results = [], left = set.length * 60, tm = null;
      var finish = function () {
        clearInterval(tm);
        var by = {}, rev = {};
        results.forEach(function (r) {
          var b = by[r.q.s] = by[r.q.s] || { n: 0, c: 0 }; b.n++; if (r.ok) b.c++;
          if (!r.ok) rev[r.q.s + '|' + r.q.kind] = r.q;
        });
        var rows = Object.keys(by).map(function (k) { return '<tr><td>' + esc(subj[k].name) + '</td><td>' + by[k].c + ' / ' + by[k].n + '</td><td>' + pct(by[k].c, by[k].n) + '%</td></tr>'; }).join('');
        var rv = Object.keys(rev).map(function (k) { var q = rev[k]; return '<li>' + esc(kindLabel(q.kind)) + ' <small class="muted">(' + esc(subj[q.s].name) + ')</small></li>'; }).join('');
        pHost.innerHTML = '<div class="quiz"><h2>Result</h2><p class="score">' + score + ' / ' + set.length + '</p><p>' + pct(score, set.length) + '% correct' +
          (results.length < set.length ? '. ' + (set.length - results.length) + ' unanswered.' : '.') + '</p>' +
          '<div class="tbl-wrap"><table class="tbl"><tr><th>Subject</th><th>Correct</th><th>Accuracy</th></tr>' + rows + '</table></div>' +
          (rv ? '<h3>Question styles to revisit</h3><ul>' + rv + '</ul>' : '<p><b>No wrong answers. Try another question style.</b></p>') +
          '<div class="cta"><button class="btn" id="again">Practise again</button><a class="btn ghost" href="/dashboard/">View dashboard</a></div></div>';
        $('again').addEventListener('click', setup);
      };
      var showTime = function () {
        var t = $('timer'); if (!t) return;
        t.textContent = Math.floor(left / 60) + ':' + ('0' + (left % 60)).slice(-2);
        if (left <= 60) t.classList.add('low');
      };
      var tick = function () { left--; showTime(); if (left <= 0) finish(); };
      var next = function () {
        if (i >= set.length) return finish();
        var q = set[i];
        pHost.innerHTML = '<div class="quiz card"><div class="row" style="margin:0 0 .8rem"><span class="muted">' + esc(subj[q.s].name) + ' · ' + esc(kindLabel(q.kind)) + '</span>' +
          (mode === 'timed' ? '<span class="timer" id="timer"></span>' : '') + '</div>' +
          '<div class="progress"><i style="width:' + pct(i, set.length) + '%"></i></div><div id="qh"></div>' +
          '<div class="row"><span class="muted">Question ' + (i + 1) + ' of ' + set.length + '</span><div><button class="linkbtn" id="end">End now</button> ' +
          '<button class="btn" id="nx" disabled>' + (i + 1 === set.length ? 'Finish' : 'Next') + '</button></div></div></div>';
        showTime();
        renderQuestion($('qh'), q, function (ok) {
          if (ok) score++; results.push({ q: q, ok: ok }); $('nx').disabled = false; $('nx').focus();
        });
        $('nx').addEventListener('click', function () { i++; next(); });
        $('end').addEventListener('click', finish);
      };
      if (mode === 'timed') tm = setInterval(tick, 1000);
      next();
    };
    setup();
  }

  /* ---------- Dashboard ---------- */
  var dHost = $('dash-app');
  if (dHost) {
    var draw = function () {
      var p = load().a, tot = 0, cor = 0;
      var bySub = S.map(function (s) {
        var qs = Q.filter(function (q) { return q.s === s.slug; }), a = 0, c = 0, kinds = {};
        qs.forEach(function (q) {
          var k = kinds[q.kind] = kinds[q.kind] || { n: 0, a: 0, c: 0 }; k.n++;
          var r = p[q.id]; if (r) { a++; k.a++; if (r.c) { c++; k.c++; } }
        });
        tot += a; cor += c;
        return { s: s, n: qs.length, a: a, c: c, kinds: kinds };
      });
      var practicedAreas = bySub.filter(function (b) { return b.a > 0; }).length;
      var accuracy = tot ? pct(cor, tot) + '%' : '-';
      var html = '<section class="dashboard-stats" aria-label="Progress summary">' +
        '<article class="dashboard-stat dashboard-stat-primary"><span class="dashboard-stat-label">Answered</span>' +
        '<strong>' + tot.toLocaleString() + '</strong><span class="dashboard-stat-note">of ' + Q.length.toLocaleString() + ' questions</span></article>' +
        '<article class="dashboard-stat"><span class="dashboard-stat-label">Correct</span><strong>' + cor.toLocaleString() +
        '</strong><span class="dashboard-stat-note">out of ' + tot.toLocaleString() + ' answered</span></article>' +
        '<article class="dashboard-stat"><span class="dashboard-stat-label">Accuracy</span><strong>' + accuracy +
        '</strong><span class="dashboard-stat-note">across all answered questions</span></article>' +
        '<article class="dashboard-stat"><span class="dashboard-stat-label">Areas started</span><strong>' +
        practicedAreas + '<small> / ' + S.length + '</small></strong><span class="dashboard-stat-note">competency areas</span></article>' +
        '</section>';
      if (!tot) {
        html += '<section class="dashboard-first-step"><div><p class="dashboard-eyebrow">Start here</p>' +
          '<h2>Your progress begins with one question.</h2><p>Practise a subject or build a weighted mock. Your answers will appear here automatically.</p></div>' +
          '<a class="btn" href="/practice/">Start practising <span aria-hidden="true">→</span></a></section>';
      }
      html += '<section class="dashboard-section"><header class="dashboard-section-head"><div>' +
        '<p class="dashboard-eyebrow">The full outline</p><h2>Subject coverage</h2></div>' +
        '<p>Answered questions show coverage; accuracy is based only on questions you have answered.</p></header>' +
        '<div class="dashboard-subject-grid">';
      bySub.forEach(function (b) {
        var coverage = pct(b.a, b.n);
        var subjectAccuracy = b.a ? pct(b.c, b.a) + '% accuracy' : 'Not started';
        var subjectSlug = encodeURIComponent(b.s.slug);
        html += '<article class="dashboard-subject-card"><header class="dashboard-subject-head"><h3>' +
          esc(b.s.name) + '</h3><span>' + esc(b.s.weight) + '% weight</span></header>' +
          '<div class="dashboard-subject-meta"><span>' + b.a.toLocaleString() + ' / ' + b.n.toLocaleString() +
          ' answered</span><strong>' + subjectAccuracy + '</strong></div>' +
          '<div class="dashboard-coverage" role="progressbar" aria-label="' + esc(b.s.name) +
          ' question coverage" aria-valuemin="0" aria-valuemax="100" aria-valuenow="' + coverage +
          '"><i style="width:' + coverage + '%"></i></div>' +
          '<a href="/practice/?subject=' + subjectSlug + '">Practise this area <span aria-hidden="true">→</span></a></article>';
      });
      html += '</div></section>';
      var review = [];
      bySub.forEach(function (b) {
        Object.keys(b.kinds).forEach(function (kind) {
          var x = b.kinds[kind];
          var kindAccuracy = pct(x.c, x.a);
          if (x.a > 0 && kindAccuracy < 60) {
            review.push({ kind: kindLabel(kind), subject: b.s.name, slug: b.s.slug, correct: x.c, answered: x.a, accuracy: kindAccuracy });
          }
        });
      });
      review.sort(function (a, b) { return a.accuracy - b.accuracy || b.answered - a.answered; });
      html += '<section class="dashboard-section dashboard-review"><header class="dashboard-section-head"><div>' +
        '<p class="dashboard-eyebrow">A useful next step</p><h2>Question styles to revisit</h2></div>' +
        '<span class="dashboard-review-count">' + review.length + ' to revisit</span></header>';
      if (review.length) {
        html += '<div class="dashboard-review-grid">';
        review.forEach(function (item) {
          html += '<article class="dashboard-review-card"><header><h3>' + esc(item.kind) +
            '</h3><strong>' + item.accuracy + '%</strong></header><p>' + esc(item.subject) +
            '</p><span class="dashboard-review-detail">' + item.correct + ' correct of ' +
            item.answered + ' answered</span><a href="/practice/?subject=' + encodeURIComponent(item.slug) +
            '">Practise this area <span aria-hidden="true">→</span></a></article>';
        });
        html += '</div>';
      } else {
        html += '<div class="dashboard-review-empty"><span aria-hidden="true">' + (tot ? '✓' : '-') +
          '</span><div><h3>' + (tot ? 'Nothing to revisit yet' : 'Your review list will appear here') +
          '</h3><p>' + (tot ? 'No attempted question styles are currently below 60% accuracy.' :
          'Answer a few questions to see which styles need another look.') + '</p></div></div>';
      }
      html += '</section><footer class="dashboard-footer"><p>Progress stays in this browser. Clearing browser data removes it.</p>' +
        '<div><a class="btn" href="/practice/">Keep practising <span aria-hidden="true">→</span></a>' +
        '<button class="btn ghost" id="reset">Reset progress</button></div></footer>';
      dHost.innerHTML = html;
      $('reset').addEventListener('click', function () { if (confirm('Delete all saved progress in this browser?')) { save({ a: {} }); draw(); } });
    };
    draw();
  }
})();
