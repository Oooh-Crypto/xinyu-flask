/* 成长任务：点击完成/取消，局部刷新进度与积分 */
(function () {
  function toast(msg) {
    var box = document.getElementById('toast');
    if (!box) return;
    var el = document.createElement('div');
    el.className = 'toast-item';
    el.textContent = msg;
    box.appendChild(el);
    setTimeout(function () { el.classList.add('show'); }, 10);
    setTimeout(function () { el.remove(); }, 2400);
  }

  function token() {
    var m = document.querySelector('meta[name="csrf-token"]');
    return m ? m.content : '';
  }

  var list = document.getElementById('taskList');
  if (!list) return;

  list.addEventListener('click', function (ev) {
    var btn = ev.target.closest('[data-toggle]');
    if (!btn || btn.dataset.busy) return;
    var id = btn.dataset.toggle;
    btn.dataset.busy = '1';

    fetch('/tasks/' + id + '/toggle', {
      method: 'POST',
      headers: { 'X-CSRFToken': token(), 'Content-Type': 'application/json' },
      body: '{}'
    }).then(function (r) {
      if (r.status === 401) { location.href = '/auth/login'; return null; }
      return r.json();
    }).then(function (res) {
      if (!res) return;
      if (!res.ok) { toast(res.message || '操作没有成功'); return; }
      var card = list.querySelector('[data-task="' + id + '"]');
      card.classList.toggle('done', res.done);
      btn.setAttribute('aria-pressed', res.done ? 'true' : 'false');
      document.getElementById('taskBar').style.width = res.percent + '%';
      var meta = document.querySelector('.tp-meta span');
      if (meta) meta.textContent = '今日进度 ' + res.done_count + '/3';
      var points = document.querySelector('.task-points b');
      if (points) points.textContent = res.points;
      toast(res.done ? '记下了，这一件算完成' : '已取消，想做了再点回来');
    }).catch(function () {
      toast('网络有点问题，稍后再试');
    }).finally(function () {
      delete btn.dataset.busy;
    });
  });
})();
