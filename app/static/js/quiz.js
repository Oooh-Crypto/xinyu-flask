/* 答题流程：单题渲染、上一题/下一题、提交前校验 */
(function () {
  var dataEl = document.getElementById('quizData');
  if (!dataEl) return;
  var data = JSON.parse(dataEl.textContent);
  var questions = data.questions || [];
  var options = data.options || [];
  var scale = data.scale;
  var index = 0;
  var answers = new Array(questions.length).fill(null);

  var form = document.getElementById('quizForm');
  var progress = document.getElementById('qProgress');
  var bar = document.getElementById('quizBar');
  var text = document.getElementById('qText');
  var optBox = document.getElementById('qOptions');
  var hint = document.getElementById('qHint');
  var next = document.getElementById('qNext');
  var prev = document.getElementById('qPrev');

  function render() {
    progress.textContent = '第 ' + (index + 1) + ' / ' + questions.length + ' 题';
    bar.style.width = ((index + 1) / questions.length * 100) + '%';
    text.textContent = questions[index];
    optBox.innerHTML = options.map(function (o, i) {
      var on = answers[index] === i;
      return '<div class="option ' + (on ? 'on' : '') + '" data-i="' + i + '" role="radio" tabindex="0" aria-checked="' + on + '">' +
        '<span class="mark"></span><span>' + o + '</span></div>';
    }).join('');
    optBox.querySelectorAll('.option').forEach(function (el) {
      function pick() {
        answers[index] = Number(el.dataset.i);
        optBox.querySelectorAll('.option').forEach(function (x) {
          x.classList.toggle('on', x === el);
        });
        hint.textContent = '已选择，可以继续';
      }
      el.addEventListener('click', pick);
      el.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(); }
      });
    });
    next.textContent = index === questions.length - 1 ? '提交并查看报告' : '下一题';
  }

  prev.addEventListener('click', function () {
    if (index > 0) { index--; render(); }
  });

  next.addEventListener('click', function () {
    if (answers[index] === null) { hint.textContent = '先选一个最接近的选项'; return; }
    if (index < questions.length - 1) { index++; render(); return; }
    var wrap = document.getElementById('answerInputs');
    wrap.innerHTML = answers.map(function (a, i) {
      return '<input type="hidden" name="a' + i + '" value="' + (a === null ? 0 : a) + '">';
    }).join('');
    form.submit();
  });

  render();
})();
