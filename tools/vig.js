(function(){
  const MES = ['Ene','Feb','Mar','Abr','May','Jun','Jul','Ago','Sep','Oct','Nov','Dic'];
  const LAB = {verde: 'Vigente', amarillo: 'Por revisar', rojo: 'Vencida', cot: 'Por cotización'};
  // fecha: AAAA, AAAA-MM o AAAA-MM-DD · tipo: lista | cotizacion
  window.hwVig = function(f, tipo){
    const p = String(f).split('-').map(Number), now = new Date(), y = now.getFullYear();
    let txt, m = null, est;
    if (p.length === 1) txt = p[0] + ' · mes por confirmar';
    else { txt = (p[2] ? p[2] + ' ' : '') + MES[p[1] - 1] + ' ' + p[0]; m = (y - p[0]) * 12 + (now.getMonth() + 1 - p[1]); }
    if (tipo === 'cotizacion') est = 'cot';
    else if (m === null) est = p[0] >= y ? 'amarillo' : 'rojo';
    else est = m <= 9 ? 'verde' : m <= 12 ? 'amarillo' : 'rojo';
    return {txt: txt, m: m, est: est, lab: LAB[est]};
  };
  window.hwChip = function(el, v, conFecha){
    if (!el) return;
    el.className = 'vig-chip est-' + v.est;
    el.innerHTML = '<i></i>' + v.lab + (conFecha ? ' · ' + v.txt : '');
  };
  const b = document.body.dataset;
  if (b.fecha) {
    const v = hwVig(b.fecha, b.tipo);
    document.querySelectorAll('.prov-head .vig-chip').forEach(el => hwChip(el, v, true));
    const fb = document.querySelector('#ficha .ficha-body');
    if (fb) {
      if (v.est === 'rojo' || v.est === 'amarillo') {
        const a = document.createElement('div');
        a.className = 'ficha-aviso est-' + v.est;
        a.innerHTML = v.est === 'rojo'
          ? '<b>Lista vencida (' + v.txt + ').</b> Confirma precio y disponibilidad con el proveedor antes de cotizar.'
          : '<b>Lista por revisar (' + v.txt + ').</b> Verifica con el proveedor que siga vigente.';
        fb.insertBefore(a, fb.firstChild);
      }
      if (b.acab) {
        const l = document.createElement('a');
        l.className = 'ficha-link ficha-acab'; l.href = 'acabados.html#g-' + b.prov;
        l.textContent = 'Ver acabados de este proveedor →';
        fb.appendChild(l);
      }
    }
  }
  // portada: semáforo en cada proveedor
  const VD = window.HW_VIG || {};
  document.querySelectorAll('.home-card[data-prov-card]').forEach(c => {
    const k = c.dataset.provCard.toLowerCase(), d = VD[k], sub = c.querySelector('.home-card-sub');
    if (!d || !sub) return;
    const v = hwVig(d.fecha, d.tipo), s = document.createElement('span');
    hwChip(s, v, false); s.title = v.txt; sub.prepend(s);
  });
})();
