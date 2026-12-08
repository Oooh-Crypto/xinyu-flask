/* 日记页：字数统计、标签选择 */
(function () {
  var content = document.getElementById('diaryContent');
  var count = document.getElementById('diaryCount');
  if (content && count) {
    content.addEventListener('input', function () {
      count.textContent = content.value.length + ' 字';
    });
  }
  document.querySelectorAll('#diaryTags input[type="checkbox"]').forEach(function (input) {
    input.addEventListener('change', function () {
      input.closest('label').classList.toggle('on', input.checked);
    });
  });
})();
