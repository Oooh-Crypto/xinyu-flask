/* 情绪打卡页交互：选择分值、情绪，提交校验 */
(function () {
  var scoreInput = document.getElementById('moodScore');
  var emoInput = document.getElementById('emotionValue');
  var row = document.getElementById('moodRow');
  var wrap = document.getElementById('emotionWrap');
  if (!row || !wrap) return;

  row.querySelectorAll('.mood-face').forEach(function (el) {
    function pick() {
      scoreInput.value = el.dataset.v;
      row.querySelectorAll('.mood-face').forEach(function (x) {
        x.classList.toggle('on', x === el);
      });
    }
    el.addEventListener('click', pick);
    el.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(); }
    });
  });

  wrap.querySelectorAll('.chip').forEach(function (el) {
    el.addEventListener('click', function () {
      wrap.querySelectorAll('.chip').forEach(function (x) { x.classList.remove('on'); });
      el.classList.add('on');
      emoInput.value = el.dataset.e;
    });
  });

  /* 标签最多选 3 个 */
  var checks = document.querySelectorAll('input[name="tags"]');
  checks.forEach(function (input) {
    input.addEventListener('change', function () {
      var picked = Array.prototype.filter.call(checks, function (x) { return x.checked; });
      if (picked.length > 3) {
        input.checked = false;
        window.toast('标签最多选 3 个');
      }
      input.closest('label').classList.toggle('on', input.checked);
    });
  });

  document.getElementById('checkinForm').addEventListener('submit', function (e) {
    if (!scoreInput.value || !emoInput.value) {
      e.preventDefault();
      window.toast('先选一个情绪分值和主要情绪');
    }
  });
})();
