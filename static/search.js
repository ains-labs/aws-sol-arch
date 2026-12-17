const params = new URLSearchParams(location.search);
const input = document.querySelector('#site-search-q');
const select = document.querySelector('#site-search-category');
input.value = (params.get('q') || '').trim().slice(0, input.maxLength);
select.value = params.get('category') || 'all';
if (!select.value) select.value = 'all';
const terms = input.value.toLocaleLowerCase('ko').split(/\s+/).filter(Boolean);
let count = 0;
for (const row of document.querySelectorAll('.search-result')) {
  const text = `${row.textContent} ${row.dataset.text}`.toLocaleLowerCase('ko');
  row.hidden = !(select.value === 'all' || row.dataset.topics.split(' ').includes(select.value)) || !terms.every(term => text.includes(term));
  if (!row.hidden) count++;
}
document.querySelector('#search-status').textContent = count ? `${count}개 문서` : '일치하는 문서가 없습니다. 다른 검색어나 카테고리를 선택하세요.';
