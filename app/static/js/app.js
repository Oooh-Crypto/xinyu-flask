/* 全局脚本：toast、CSRF fetch、播放器、开关、列表提示 */
(function () {
  'use strict';

  var meta = document.querySelector('meta[name="csrf-token"]');
  var CSRF = meta ? meta.getAttribute('content') : '';

  function toast(text) {
    var t = document.getElementById('toast');
    if (!t) return;
    t.textContent = text;
    t.style.opacity = 1;
    t.style.transform = 'translate(-50%,0)';
    clearTimeout(t.dataset.timer);
    var timer = setTimeout(function () {
      t.style.opacity = 0;
      t.style.transform = 'translate(-50%,-16px)';
    }, 2200);
    t.dataset.timer = timer;
  }
  window.toast = toast;

  /* 后端 flash 消息：进入页面后自动弹出一次 */
  var flashBox = document.getElementById('flash-box');
  if (flashBox) {
    var items = flashBox.querySelectorAll('.flash-item');
    if (items.length) {
      items.forEach(function (item, idx) {
        setTimeout(function () {
          item.style.opacity = 1;
          item.style.transform = 'translate(-50%,0)';
          setTimeout(function () {
            item.style.opacity = 0;
            item.style.transform = 'translate(-50%,-16px)';
          }, 2400);
        }, idx * 120);
      });
    }
  }

  /* 带 CSRF 的 fetch */
  window.apiPost = function (url, data) {
    return fetch(url, {
      method: 'POST',
      credentials: 'same-origin',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': CSRF
      },
      body: JSON.stringify(data || {})
    }).then(function (res) {
      return res.json().catch(function () { return {}; }).then(function (body) {
        if (!res.ok) throw new Error(body.message || '请求失败');
        return body;
      });
    });
  };

  /* 播放器：疗愈内容使用真实音频，其余入口退化为演示进度 */
  var playing = false, timer = null, progress = 0, audio = null, currentSrc = '';
  var ICON_PLAY = '<svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>';
  var ICON_PAUSE = '<svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><path d="M7 5h4v14H7zM13 5h4v14h-4z"/></svg>';

  function fmtTime(s) {
    s = Math.max(0, Math.floor(s || 0));
    var m = Math.floor(s / 60), x = s % 60;
    return (m < 10 ? '0' : '') + m + ':' + (x < 10 ? '0' : '') + x;
  }

  function audioEl() {
    if (!audio) {
      audio = document.createElement('audio');
      audio.loop = true;
      audio.preload = 'auto';
      audio.style.display = 'none';
      document.body.appendChild(audio);
      audio.addEventListener('timeupdate', function () {
        var dur = audio.duration || 0;
        var bar = document.getElementById('playerBar');
        var t = document.getElementById('playerTime');
        if (dur) {
          if (bar) bar.style.width = Math.min(100, audio.currentTime / dur * 100) + '%';
          if (t) t.textContent = fmtTime(audio.currentTime) + ' / ' + fmtTime(dur);
        }
      });
      audio.addEventListener('play', function () { setIcon(true); });
      audio.addEventListener('pause', function () { setIcon(false); });
    }
    return audio;
  }

  function setIcon(v) {
    playing = v;
    var btn = document.getElementById('playerToggle');
    if (btn) btn.innerHTML = v ? ICON_PAUSE : ICON_PLAY;
  }

  function setPlaying(v) {
    setIcon(v);
    clearInterval(timer);
    if (currentSrc) {
      if (v) {
        audioEl().play().catch(function () {
          setIcon(false);
          window.toast('浏览器拦截了自动播放，请再点一次播放键');
        });
      } else {
        audioEl().pause();
      }
      return;
    }
    if (v) {
      timer = setInterval(function () {
        progress = Math.min(98, progress + 1.2);
        var bar = document.getElementById('playerBar');
        if (bar) bar.style.width = progress + '%';
      }, 1200);
    }
  }

  function openPlayer(title, minutes, src) {
    var p = document.getElementById('player');
    if (!p) return;
    document.getElementById('playerTitle').textContent = title;
    document.getElementById('playerBar').style.width = '0%';
    document.getElementById('playerTime').textContent = '00:00 / --:--';
    p.classList.add('show');
    progress = 0;
    if (src) {
      var el = audioEl();
      if (src !== currentSrc) {
        currentSrc = src;
        el.src = src;
        el.currentTime = 0;
      } else {
        el.currentTime = 0;
      }
      setPlaying(true);
    } else {
      currentSrc = '';
      if (audio) audio.pause();
      document.getElementById('playerTime').textContent = '00:00 / 0' + (minutes || 6) + ':00';
      document.getElementById('playerBar').style.width = '2%';
      setPlaying(true);
    }
  }
  window.openPlayer = openPlayer;

  var toggle = document.getElementById('playerToggle');
  if (toggle) toggle.addEventListener('click', function () { setPlaying(!playing); });
  var close = document.getElementById('playerClose');
  if (close) close.addEventListener('click', function () {
    if (audio) audio.pause();
    clearInterval(timer);
    setIcon(false);
    document.getElementById('playerBar').style.width = '0%';
    document.getElementById('player').classList.remove('show');
  });

  /* 偏好开关：点击后写入隐藏值并提交表单 */
  document.querySelectorAll('[data-switch-form]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var form = document.getElementById(btn.getAttribute('data-switch-form'));
      var input = form.querySelector('input[type="hidden"]');
      var next = !btn.classList.contains('on');
      btn.classList.toggle('on', next);
      input.value = next ? '1' : '0';
      form.submit();
    });
  });

  document.querySelectorAll('.list-link[data-toast]').forEach(function (el) {
    el.addEventListener('click', function () { toast(el.getAttribute('data-toast')); });
  });

  /* 确认类操作 */
  document.querySelectorAll('form[data-confirm]').forEach(function (form) {
    form.addEventListener('submit', function (e) {
      if (!window.confirm(form.getAttribute('data-confirm'))) e.preventDefault();
    });
  });
})();
