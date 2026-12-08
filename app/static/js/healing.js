/* 疗愈内容：播放条 + 收藏 */
(function () {
  document.querySelectorAll('#contentGrid .play').forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      e.stopPropagation();
      window.openPlayer(btn.dataset.title, btn.dataset.dur, btn.dataset.src);
      window.apiPost('/healing/' + btn.dataset.id + '/play', {}).then(function () {
        window.toast('正在播放：' + btn.dataset.title);
      }).catch(function (err) { window.toast(err.message); });
    });
  });

  document.querySelectorAll('.fav-btn').forEach(function (btn) {
    btn.addEventListener('click', function () {
      window.apiPost('/healing/' + btn.dataset.id + '/favorite', {}).then(function (res) {
        btn.classList.toggle('fav', res.favorite);
        btn.textContent = res.favorite ? '已收藏' : '收藏';
        window.toast(res.message);
      }).catch(function (err) { window.toast(err.message); });
    });
  });
})();
