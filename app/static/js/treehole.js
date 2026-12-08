/* 树洞：点赞、举报、标签选择 */
(function () {
  document.querySelectorAll('.like-btn').forEach(function (btn) {
    btn.addEventListener('click', function () {
      window.apiPost('/community/post/' + btn.dataset.id + '/like', {}).then(function (res) {
        btn.classList.toggle('liked', res.liked);
        btn.querySelector('.like-count').textContent = res.likes;
      }).catch(function (err) { window.toast(err.message); });
    });
  });

  document.querySelectorAll('.report-btn').forEach(function (btn) {
    btn.addEventListener('click', function () {
      if (!window.confirm('确定举报这条帖子吗？我们会人工复核。')) return;
      window.apiPost('/community/post/' + btn.dataset.id + '/report', {}).then(function (res) {
        window.toast(res.message);
      }).catch(function (err) { window.toast(err.message); });
    });
  });

  document.querySelectorAll('.chip-check input').forEach(function (input) {
    input.addEventListener('change', function () {
      var box = input.closest('label');
      var checks = document.querySelectorAll('.chip-check input');
      var picked = Array.prototype.filter.call(checks, function (x) { return x.checked; });
      if (picked.length > 3) { input.checked = false; window.toast('标签最多选 3 个'); }
      box.classList.toggle('on', input.checked);
    });
  });
})();
