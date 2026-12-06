function esc(v){return String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
async function load(){
 const [o,m,d,ml]=await Promise.all([
  fetch('/api/overview').then(r=>r.json()),
  fetch('/api/modules').then(r=>r.json()),
  fetch('/api/data/catalog').then(r=>r.json()),
  fetch('/api/ml/status').then(r=>r.json())
 ]);
 document.querySelector('#kpis').innerHTML=o.kpis.map(x=>`<article><small>${esc(x.name)}</small><b>${esc(x.value)}</b><small>${esc(x.unit)}</small></article>`).join('');
 document.querySelector('#modules').innerHTML=m.modules.map(x=>`<article><small>${esc(x.group)}</small><h3>${esc(x.name)}</h3><p>${esc(x.summary)}</p><small>${esc(x.status)}</small></article>`).join('');
 document.querySelector('#datasets').innerHTML=d.datasets.map(x=>`<article><small>${esc(x.data_class)} · ${esc(x.status)}</small><h3>${esc(x.name)}</h3><p><b>جغرافیا:</b> ${esc(x.geography)}</p><p><b>ماژول‌ها:</b> ${esc(x.modules.join('، '))}</p><p><b>محدودیت:</b> ${esc(x.limitation)}</p><p><b>مجوز:</b> ${esc(x.license)}</p><a href="${esc(x.source)}" target="_blank" rel="noopener">منبع داده</a></article>`).join('');
 const met=ml.metrics;
 document.querySelector('#mlstatus').innerHTML=met?`<p><b>${esc(ml.benchmark)}</b></p><p>MAE: ${met.test.mae.toFixed(4)} · RMSE: ${met.test.rmse.toFixed(4)} · R²: ${met.test.r2.toFixed(4)}</p><p>MAE baseline: ${met.persistence_baseline.mae.toFixed(4)} · بهبود نسبی: ${met.relative_mae_improvement_percent.toFixed(2)}%</p><p><b>وضعیت پذیرش مدل:</b> ${esc(met.promotion_status)}</p><p>${esc(ml.warning)}</p><a href="${esc(ml.model_artifact_url)}" target="_blank" rel="noopener">دریافت مدل آموزش‌دیده و گزارش از GitHub Actions</a>`:'مدل/گزارش هنوز در این استقرار در دسترس نیست.';
}
document.querySelector('#run').addEventListener('click',async()=>{const v=id=>Number(document.getElementById(id).value);const r=await fetch('/api/scenario',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({feed_cost:v('feed'),energy_cost:v('energy'),demand_index:v('demand'),production_rate:v('rate')})});document.querySelector('#result').textContent=JSON.stringify(await r.json(),null,2)});
load().catch(e=>{document.querySelector('#kpis').textContent='خطا در دریافت API: '+e.message;document.querySelector('#datasets').textContent='کاتالوگ داده بارگذاری نشد.'});
