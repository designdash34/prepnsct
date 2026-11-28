(function () {
  'use strict';

  var list = document.getElementById('subject-question-list');
  var count = document.getElementById('subject-question-count');
  var button = document.getElementById('subject-more');
  if (!list || !count || !button) return;

  var questions = list.querySelectorAll('.qa');
  var pageSize = 20;
  var visibleCount = Math.min(pageSize, questions.length);

  function update() {
    for (var i = 0; i < questions.length; i++) {
      questions[i].hidden = i >= visibleCount;
    }

    count.textContent = 'Showing ' + visibleCount + ' of ' + questions.length + ' questions';
    button.hidden = visibleCount >= questions.length;
    if (!button.hidden) {
      button.textContent = 'Show ' + Math.min(pageSize, questions.length - visibleCount) + ' more questions';
    }
  }

  button.addEventListener('click', function () {
    visibleCount = Math.min(visibleCount + pageSize, questions.length);
    update();
  });

  update();
})();
