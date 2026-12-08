/* AI 陪伴：发送消息、打字效果、危机卡片、清空会话 */
(function () {
  var body = document.getElementById('chatBody');
  var input = document.getElementById('chatInput');
  var sendBtn = document.getElementById('chatSend');
  var clearBtn = document.getElementById('chatClear');
  if (!body) return;

  function scroll() { body.scrollTop = body.scrollHeight; }

  function append(text, who, risky) {
    var wrap = document.createElement('div');
    wrap.className = 'msg' + (who === 'user' ? ' user' : '');
    var ava = document.createElement('span');
    ava.className = 'ava';
    ava.textContent = who === 'user' ? (document.querySelector('.userchip .ava') || {}).textContent || '我' : '屿';
    if (who === 'user') ava.style.background = 'linear-gradient(140deg,#C7B08D,#99784F)';
    var bubble = document.createElement('div');
    bubble.className = 'bubble' + (risky ? ' risk-card' : '');
    bubble.textContent = text;
    wrap.appendChild(ava);
    wrap.appendChild(bubble);
    body.appendChild(wrap);
    scroll();
    return bubble;
  }

  function typing(text) {
    var bubble = append('', 'bot', false);
    var i = 0;
    var timer = setInterval(function () {
      bubble.textContent = text.slice(0, i += 2);
      scroll();
      if (i >= text.length) clearInterval(timer);
    }, 45);
  }

  function send(text) {
    var val = (text || input.value).trim();
    if (!val) return;
    append(val, 'user');
    input.value = '';
    sendBtn.disabled = true;
    window.apiPost('/companion/send', { text: val }).then(function (res) {
      if (res.risk) {
        var box = append('', 'bot', true);
        box.innerHTML = '<b>我很在意你刚才说的话。</b><br>' + res.reply;
        scroll();
      } else {
        typing(res.reply);
      }
    }).catch(function (err) {
      window.toast(err.message);
    }).finally(function () {
      sendBtn.disabled = false;
    });
  }

  sendBtn.addEventListener('click', function () { send(); });
  input.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send(); }
  });
  document.querySelectorAll('.quick .chip').forEach(function (el) {
    el.addEventListener('click', function () { send(el.dataset.quick); });
  });

  if (clearBtn) {
    clearBtn.addEventListener('click', function () {
      if (!window.confirm('清空后这段对话不再保留，确定吗？')) return;
      window.apiPost('/companion/clear', {}).then(function () {
        body.innerHTML = '<div class="msg"><span class="ava">屿</span><div class="bubble">会话已清空。想说的时候，随时回来。</div></div>';
      }).catch(function (err) { window.toast(err.message); });
    });
  }

  scroll();
})();
