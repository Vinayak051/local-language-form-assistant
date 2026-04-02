// document.addEventListener('DOMContentLoaded', () => {

//   // ============================================================
//   // CONFIG
//   // ============================================================
//   const PAGE_ORDER = [
//     'page-identity', 'page-contact', 'page-occupation',
//     'page-family',   'page-bank',    'page-review'
//   ];

//   // Maps each page-id → { label, fields[] } for the Review page
//   const SECTION_MAP = {
//     'page-identity':   { label: 'Identity & KYC',   fields: ['applicant_name','dob','gender','aadhaar_number','pan_number'] },
//     'page-contact':    { label: 'Contact & Address', fields: ['phone_number','village_city','district','state','pincode'] },
//     'page-occupation': { label: 'Occupation',        fields: ['occupation_type','annual_income','employer_farm_name'] },
//     'page-family':     { label: 'Family Details',    fields: ['father_name','mother_name','num_dependents'] },
//     'page-bank':       { label: 'Bank Details',      fields: ['bank_name','account_number','ifsc_code'] },
//   };

//   const FIELD_LABELS = {
//     applicant_name: 'Full Name',         dob: 'Date of Birth',
//     gender: 'Gender',                    aadhaar_number: 'Aadhaar Number',
//     pan_number: 'PAN Number',            phone_number: 'Mobile Number',
//     village_city: 'Village / City',      district: 'District',
//     state: 'State',                      pincode: 'Pincode',
//     occupation_type: 'Occupation Type',  annual_income: 'Annual Income (₹)',
//     employer_farm_name: 'Employer / Farm', father_name: "Father's Name",
//     mother_name: "Mother's Name",        num_dependents: 'No. of Dependents',
//     bank_name: 'Bank Name',              account_number: 'Account Number',
//     ifsc_code: 'IFSC Code',
//   };

//   // ============================================================
//   // DOM REFS
//   // ============================================================
//   const form          = document.getElementById('multi-step-form');
//   const pages         = document.querySelectorAll('.page');
//   const reviewContent = document.getElementById('review-content');
//   const progressFill  = document.getElementById('progress-fill');

//   const floater       = document.getElementById('ai-floater');
//   const modal         = document.getElementById('ai-modal');
//   const closeBtn      = document.getElementById('ai-close');
//   const step1         = document.getElementById('step-1');
//   const step2         = document.getElementById('step-2');
//   const langSelect    = document.getElementById('lang-select');
//   const btnLangNext   = document.getElementById('btn-lang-next');
//   const explanationEl = document.getElementById('ai-explanation');
//   const btnAutofill   = document.getElementById('btn-autofill');
//   const aiInput       = document.getElementById('ai-input');
//   const aiSpinner     = document.getElementById('ai-spinner');
//   const aiError       = document.getElementById('ai-error');

//   // ============================================================
//   // TOAST SYSTEM
//   // ============================================================
//   function showToast(message, type = 'success') {
//     const container = document.getElementById('toast-container');
//     const toast = document.createElement('div');
//     toast.className = `toast toast-${type}`;
//     toast.innerHTML = `<span class="toast-icon">${type === 'success' ? '✅' : '❌'}</span><span class="toast-msg">${message}</span>`;
//     container.appendChild(toast);
//     requestAnimationFrame(() => requestAnimationFrame(() => toast.classList.add('toast-show')));
//     setTimeout(() => {
//       toast.classList.remove('toast-show');
//       setTimeout(() => toast.remove(), 400);
//     }, 3500);
//   }

//   // ============================================================
//   // FORM DATA: SAVE / LOAD
//   // ============================================================
//   function getAllFields() {
//     return form.querySelectorAll('input, select, textarea');
//   }

//   function saveFormData() {
//     const data = {};
//     getAllFields().forEach(f => { if (f.name) data[f.name] = f.value; });
//     localStorage.setItem('formData', JSON.stringify(data));
//   }

//   function loadFormData() {
//     const saved = JSON.parse(localStorage.getItem('formData') || '{}');
//     getAllFields().forEach(f => {
//       if (f.name && saved[f.name] !== undefined) f.value = saved[f.name];
//     });
//   }

//   // ============================================================
//   // PROGRESS BAR
//   // ============================================================
//   function updateProgress(pageId) {
//     const idx = PAGE_ORDER.indexOf(pageId);
//     // idx: 0-5 for 6 pages
//     const totalSteps = PAGE_ORDER.length; 
//     const stepEls = document.querySelectorAll('.progress-step');

//     stepEls.forEach((el, i) => {
//       el.classList.remove('active', 'completed');
//       if (i < idx)      el.classList.add('completed');
//       else if (i === idx) el.classList.add('active');
//     });

//     const pct = (idx / (totalSteps - 1)) * 100;
//     progressFill.style.width = `${pct}%`;
//   }

//   // ============================================================
//   // REVIEW PAGE
//   // ============================================================
//   function updateReviewPage() {
//     const data = JSON.parse(localStorage.getItem('formData') || '{}');
//     reviewContent.innerHTML = '';

//     for (const [pageId, section] of Object.entries(SECTION_MAP)) {
//       const card = document.createElement('div');
//       card.className = 'review-section';

//       const header = document.createElement('div');
//       header.className = 'review-section-header';
//       header.innerHTML = `
//         <span class="review-section-title">${section.label}</span>
//         <button type="button" class="edit-btn" data-page="${pageId}">Edit</button>
//       `;
//       card.appendChild(header);

//       section.fields.forEach(fieldId => {
//         const val   = (data[fieldId] || '').trim();
//         const label = FIELD_LABELS[fieldId] || fieldId;
//         const row   = document.createElement('div');
//         row.className = 'review-row';
//         row.innerHTML = `
//           <span class="review-label">${label}</span>
//           <span class="review-value">${val || '<em class="empty-val">Not provided</em>'}</span>
//         `;
//         card.appendChild(row);
//       });

//       reviewContent.appendChild(card);
//     }

//     // Wire edit buttons
//     reviewContent.querySelectorAll('.edit-btn').forEach(btn => {
//       btn.addEventListener('click', () => switchPage(btn.dataset.page));
//     });
//   }

//   // ============================================================
//   // NAVIGATION
//   // ============================================================
//   function switchPage(targetId) {
//     saveFormData();
//     pages.forEach(p => p.classList.remove('active'));
//     document.getElementById(targetId).classList.add('active');
//     updateProgress(targetId);
//     if (targetId === 'page-review') updateReviewPage();
//     window.scrollTo({ top: 0, behavior: 'smooth' });
//   }

//   document.querySelectorAll('.next-btn').forEach(btn =>
//     btn.addEventListener('click', () => switchPage(btn.dataset.next))
//   );
//   document.querySelectorAll('.prev-btn').forEach(btn =>
//     btn.addEventListener('click', () => switchPage(btn.dataset.prev))
//   );

//   getAllFields().forEach(f => f.addEventListener('input', saveFormData));

//   loadFormData();
//   updateProgress('page-identity');

//   // ============================================================
//   // AI MODAL — OPEN / CLOSE
//   // ============================================================
//   function openModal() {
//     step1.classList.add('active');
//     step2.classList.remove('active');
//     aiInput.value    = '';
//     aiError.textContent = '';
//     modal.classList.add('modal-open');
//   }

//   function closeModal() { modal.classList.remove('modal-open'); }

//   floater.addEventListener('click', () =>
//     modal.classList.contains('modal-open') ? closeModal() : openModal()
//   );
//   closeBtn.addEventListener('click', closeModal);

//   function getCurrentPageId() {
//     const active = document.querySelector('.page.active');
//     return active ? active.id.replace('page-', '') : 'identity';
//   }

//   // ============================================================
//   // AI MODAL — STEP 1: language select → fetch prompt
//   // ============================================================
//   btnLangNext.addEventListener('click', async () => {
//     const lang   = langSelect.value;
//     const pageId = getCurrentPageId();

//     step1.classList.remove('active');
//     step2.classList.add('active');
//     explanationEl.textContent = 'Loading…';
//     aiError.textContent = '';

//     try {
//       const res  = await fetch('/api/explain-page', {
//         method:  'POST',
//         headers: { 'Content-Type': 'application/json' },
//         body:    JSON.stringify({ page_id: pageId, language: lang }),
//       });
//       const data = await res.json();
//       explanationEl.textContent = data.explanation;
//     } catch {
//       explanationEl.textContent = 'Describe your details and I will fill the form for you.';
//     }
//   });

//   // ============================================================
//   // AI MODAL — STEP 2: auto-fill
//   // ============================================================
//   btnAutofill.addEventListener('click', async () => {
//     const text = aiInput.value.trim();
//     if (!text) return;

//     // Disable button, show spinner
//     btnAutofill.disabled = true;
//     aiSpinner.style.display = 'block';
//     aiError.textContent = '';

//     try {
//       const res = await fetch('/api/process-text', {
//         method:  'POST',
//         headers: { 'Content-Type': 'application/json' },
//         body:    JSON.stringify({ text }),
//       });

//       if (!res.ok) throw new Error('Network response failed');

//       const data = await res.json();

//       if (data.extracted_data) {
//         let filled = 0;

//         for (const [key, value] of Object.entries(data.extracted_data)) {
//           if (!value) continue;                          // skip null/empty

//           const field = document.getElementById(key);
//           if (!field) continue;

//           // Do NOT overwrite existing user-typed data
//           if (field.value && field.value.trim()) continue;

//           field.value = value;
//           field.classList.remove('autofilled');
//           // Force reflow so the CSS animation restarts
//           void field.offsetWidth;
//           field.classList.add('autofilled');
//           filled++;
//         }

//         saveFormData();
//         if (getCurrentPageId() === 'review') updateReviewPage();

//         if (filled > 0) {
//           showToast(`${filled} field${filled > 1 ? 's' : ''} auto-filled!`, 'success');
//           setTimeout(() => { closeModal(); step2.classList.remove('active'); step1.classList.add('active'); }, 1200);
//         } else {
//           aiError.textContent = 'No new fields found. Try describing your details differently.';
//         }
//       }
//     } catch {
//       aiError.textContent = 'Processing failed. Check your connection or backend.';
//       showToast('Auto-fill failed. Please try again.', 'error');
//     } finally {
//       btnAutofill.disabled = false;
//       aiSpinner.style.display = 'none';
//     }
//   });

//   // ============================================================
//   // FINAL SUBMIT
//   // ============================================================
//   form.addEventListener('submit', e => {
//     e.preventDefault();
//     localStorage.removeItem('formData');
//     form.reset();
//     reviewContent.innerHTML = '';
//     pages.forEach(p => p.classList.remove('active'));
//     document.getElementById('page-identity').classList.add('active');
//     updateProgress('page-identity');
//     showToast('🎉 Application submitted! Your session has been cleared.', 'success');
//   });

// });

document.addEventListener('DOMContentLoaded', () => {

  // ============================================================
  // CONFIG
  // ============================================================
  const PAGE_ORDER = [
    'page-identity', 'page-contact', 'page-occupation',
    'page-family',   'page-bank',    'page-review'
  ];

  // Maps each page-id → { label, fields[] } for the Review page
  const SECTION_MAP = {
    'page-identity':   { label: 'Identity & KYC',   fields: ['applicant_name','dob','gender','aadhaar_number','pan_number'] },
    'page-contact':    { label: 'Contact & Address', fields: ['phone_number','village_city','district','state','pincode'] },
    'page-occupation': { label: 'Occupation',        fields: ['occupation_type','annual_income','employer_farm_name'] },
    'page-family':     { label: 'Family Details',    fields: ['father_name','mother_name','num_dependents'] },
    'page-bank':       { label: 'Bank Details',      fields: ['bank_name','account_number','ifsc_code'] },
  };

  const FIELD_LABELS = {
    applicant_name: 'Full Name',         dob: 'Date of Birth',
    gender: 'Gender',                    aadhaar_number: 'Aadhaar Number',
    pan_number: 'PAN Number',            phone_number: 'Mobile Number',
    village_city: 'Village / City',      district: 'District',
    state: 'State',                      pincode: 'Pincode',
    occupation_type: 'Occupation Type',  annual_income: 'Annual Income (₹)',
    employer_farm_name: 'Employer / Farm', father_name: "Father's Name",
    mother_name: "Mother's Name",        num_dependents: 'No. of Dependents',
    bank_name: 'Bank Name',              account_number: 'Account Number',
    ifsc_code: 'IFSC Code',
  };

  // ============================================================
  // DOM REFS
  // ============================================================
  const form          = document.getElementById('multi-step-form');
  const pages         = document.querySelectorAll('.page');
  const reviewContent = document.getElementById('review-content');
  const progressFill  = document.getElementById('progress-fill');

  const floater       = document.getElementById('ai-floater');
  const modal         = document.getElementById('ai-modal');
  const closeBtn      = document.getElementById('ai-close');
  const step1         = document.getElementById('step-1');
  const step2         = document.getElementById('step-2');
  const langSelect    = document.getElementById('lang-select');
  const btnLangNext   = document.getElementById('btn-lang-next');
  const explanationEl = document.getElementById('ai-explanation');
  const btnAutofill   = document.getElementById('btn-autofill');
  const aiInput       = document.getElementById('ai-input');
  const aiSpinner     = document.getElementById('ai-spinner');
  const aiError       = document.getElementById('ai-error');

  // ============================================================
  // TOAST SYSTEM
  // ============================================================
  function showToast(message, type = 'success') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `<span class="toast-icon">${type === 'success' ? '✅' : '❌'}</span><span class="toast-msg">${message}</span>`;
    container.appendChild(toast);
    requestAnimationFrame(() => requestAnimationFrame(() => toast.classList.add('toast-show')));
    setTimeout(() => {
      toast.classList.remove('toast-show');
      setTimeout(() => toast.remove(), 400);
    }, 3500);
  }

  // ============================================================
  // FORM DATA: SAVE / LOAD
  // ============================================================
  function getAllFields() {
    return form.querySelectorAll('input, select, textarea');
  }

  function saveFormData() {
    const data = {};
    getAllFields().forEach(f => { if (f.name) data[f.name] = f.value; });
    localStorage.setItem('formData', JSON.stringify(data));
  }

  function loadFormData() {
    const saved = JSON.parse(localStorage.getItem('formData') || '{}');
    getAllFields().forEach(f => {
      if (f.name && saved[f.name] !== undefined) f.value = saved[f.name];
    });
  }

  // ============================================================
  // PROGRESS BAR
  // ============================================================
  function updateProgress(pageId) {
    const idx = PAGE_ORDER.indexOf(pageId);
    // idx: 0-5 for 6 pages
    const totalSteps = PAGE_ORDER.length; 
    const stepEls = document.querySelectorAll('.progress-step');

    stepEls.forEach((el, i) => {
      el.classList.remove('active', 'completed');
      if (i < idx)      el.classList.add('completed');
      else if (i === idx) el.classList.add('active');
    });

    const pct = (idx / (totalSteps - 1)) * 100;
    progressFill.style.width = `${pct}%`;
  }

  // ============================================================
  // REVIEW PAGE
  // ============================================================
  function updateReviewPage() {
    const data = JSON.parse(localStorage.getItem('formData') || '{}');
    reviewContent.innerHTML = '';

    for (const [pageId, section] of Object.entries(SECTION_MAP)) {
      const card = document.createElement('div');
      card.className = 'review-section';

      const header = document.createElement('div');
      header.className = 'review-section-header';
      header.innerHTML = `
        <span class="review-section-title">${section.label}</span>
        <button type="button" class="edit-btn" data-page="${pageId}">Edit</button>
      `;
      card.appendChild(header);

      section.fields.forEach(fieldId => {
        const val   = (data[fieldId] || '').trim();
        const label = FIELD_LABELS[fieldId] || fieldId;
        const row   = document.createElement('div');
        row.className = 'review-row';
        row.innerHTML = `
          <span class="review-label">${label}</span>
          <span class="review-value">${val || '<em class="empty-val">Not provided</em>'}</span>
        `;
        card.appendChild(row);
      });

      reviewContent.appendChild(card);
    }

    // Wire edit buttons
    reviewContent.querySelectorAll('.edit-btn').forEach(btn => {
      btn.addEventListener('click', () => switchPage(btn.dataset.page));
    });
  }

  // ============================================================
  // NAVIGATION
  // ============================================================
  function switchPage(targetId) {
    saveFormData();
    pages.forEach(p => p.classList.remove('active'));
    document.getElementById(targetId).classList.add('active');
    updateProgress(targetId);
    if (targetId === 'page-review') updateReviewPage();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  document.querySelectorAll('.next-btn').forEach(btn =>
    btn.addEventListener('click', () => switchPage(btn.dataset.next))
  );
  document.querySelectorAll('.prev-btn').forEach(btn =>
    btn.addEventListener('click', () => switchPage(btn.dataset.prev))
  );

  getAllFields().forEach(f => f.addEventListener('input', saveFormData));

  loadFormData();
  updateProgress('page-identity');

  // ============================================================
  // AI MODAL — OPEN / CLOSE
  // ============================================================
  function openModal() {
    step1.classList.add('active');
    step2.classList.remove('active');
    aiInput.value    = '';
    aiError.textContent = '';
    modal.classList.add('modal-open');
  }

  function closeModal() { modal.classList.remove('modal-open'); }

  floater.addEventListener('click', () =>
    modal.classList.contains('modal-open') ? closeModal() : openModal()
  );
  closeBtn.addEventListener('click', closeModal);

  function getCurrentPageId() {
    const active = document.querySelector('.page.active');
    return active ? active.id.replace('page-', '') : 'identity';
  }

  // ============================================================
  // AI MODAL — STEP 1: language select → fetch prompt
  // ============================================================
  btnLangNext.addEventListener('click', async () => {
    const lang   = langSelect.value;
    const pageId = getCurrentPageId();

    step1.classList.remove('active');
    step2.classList.add('active');
    explanationEl.textContent = 'Loading…';
    aiError.textContent = '';

    try {
      const res  = await fetch('http://127.0.0.1:8000/api/explain-page', {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({ page_id: pageId, language: lang }),
      });
      const data = await res.json();
      explanationEl.textContent = data.explanation;
    } catch {
      explanationEl.textContent = 'Describe your details and I will fill the form for you.';
    }
  });

  // ============================================================
  // AI MODAL — STEP 2: auto-fill
  // ============================================================
  btnAutofill.addEventListener('click', async () => {
    const text = aiInput.value.trim();
    if (!text) return;

    // Disable button, show spinner
    btnAutofill.disabled = true;
    aiSpinner.style.display = 'block';
    aiError.textContent = '';

    try {
      const res = await fetch('http://127.0.0.1:8000/api/process-text', {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({ text }),
      });

      if (!res.ok) throw new Error('Network response failed');

      const data = await res.json();

      if (data.extracted_data) {
        let filled = 0;

        for (const [key, value] of Object.entries(data.extracted_data)) {
          if (!value) continue;                          // skip null/empty

          const field = document.getElementById(key);
          if (!field) continue;

          // Do NOT overwrite existing user-typed data
          if (field.value && field.value.trim()) continue;

          field.value = value;
          field.classList.remove('autofilled');
          // Force reflow so the CSS animation restarts
          void field.offsetWidth;
          field.classList.add('autofilled');
          filled++;
        }

        saveFormData();
        if (getCurrentPageId() === 'review') updateReviewPage();

        if (filled > 0) {
          showToast(`${filled} field${filled > 1 ? 's' : ''} auto-filled!`, 'success');
          setTimeout(() => { closeModal(); step2.classList.remove('active'); step1.classList.add('active'); }, 1200);
        } else {
          aiError.textContent = 'No new fields found. Try describing your details differently.';
        }
      }
    } catch {
      aiError.textContent = 'Processing failed. Check your connection or backend.';
      showToast('Auto-fill failed. Please try again.', 'error');
    } finally {
      btnAutofill.disabled = false;
      aiSpinner.style.display = 'none';
    }
  });

  // ============================================================
  // FINAL SUBMIT
  // ============================================================
  form.addEventListener('submit', e => {
    e.preventDefault();
    localStorage.removeItem('formData');
    form.reset();
    reviewContent.innerHTML = '';
    pages.forEach(p => p.classList.remove('active'));
    document.getElementById('page-identity').classList.add('active');
    updateProgress('page-identity');
    showToast('🎉 Application submitted! Your session has been cleared.', 'success');
  });

});