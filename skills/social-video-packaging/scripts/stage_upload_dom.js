/* Shared DOM operations. No publish/submit/review operation is provided. */
(ctx) => {
  const visible = e => !!(e && e.getClientRects().length);
  const editable = e => e && (e.isContentEditable || e.tagName === 'TEXTAREA' ||
    (e.tagName === 'INPUT' && ['text', 'search', ''].includes(e.type)));
  const value = e => e.isContentEditable ? e.innerText : e.value;
  const one = selector => {
    const nodes = [...document.querySelectorAll(selector)];
    if (nodes.length !== 1) throw Error(`Expected one element, found ${nodes.length}: ${selector}`);
    return nodes[0];
  };
  const fileNode = selector => {
    const e = one(selector);
    if (e.tagName !== 'INPUT' || e.type !== 'file') throw Error('Target is not a file input');
    return e;
  };
  if (ctx.op === 'inspect') {
    return {
      url: location.origin + location.pathname, title: document.title,
      login_prompt: [...document.querySelectorAll('h1,h2,h3,[role="dialog"]')]
        .filter(visible).some(e => /扫码登录|登录账号|手机号登录/.test(e.innerText)),
      files: [...document.querySelectorAll('input[type="file"]')].map((e,i) => ({
        index:i, id:e.id, name:e.name, accept:e.accept, multiple:e.multiple,
        files:[...e.files].map(f=>({name:f.name,size:f.size})),
        className:String(e.className||'')
      })),
      fields: [...document.querySelectorAll('input[type="text"],input:not([type]),textarea,[contenteditable="true"]')]
        .filter(visible).map(e=>({tag:e.tagName,id:e.id,name:e.name || '',
          placeholder:e.getAttribute('placeholder') || e.getAttribute('data-placeholder') || '',
          role:e.getAttribute('role'), nonempty:!!String(value(e)||'').trim()})),
      dialogs: [...document.querySelectorAll('[role="dialog"]')].filter(visible)
        .map(e=>({text:e.innerText.slice(0,350)}))
    };
  }
  if (ctx.op === 'field') {
    const e=one(ctx.selector);
    if (!editable(e)) throw Error('Target is not a text field');
    const old=String(value(e)||'');
    if (old===ctx.value) return {status:'already_matches'};
    if (old.trim() && !ctx.overwrite) return {status:'preserved_nonempty',characters:old.length};
    if(e.isContentEditable) {
      e.focus(); e.textContent=ctx.value;
      e.dispatchEvent(new InputEvent('input',{bubbles:true,inputType:'insertText',data:ctx.value}));
    } else {
      const proto=e.tagName==='TEXTAREA' ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
      Object.getOwnPropertyDescriptor(proto,'value').set.call(e,ctx.value);
      e.dispatchEvent(new Event('input',{bubbles:true}));
    }
    e.dispatchEvent(new Event('change',{bubbles:true})); e.blur();
    if(String(value(e)||'')!==ctx.value) throw Error('Visible field readback mismatch');
    return {status:'filled_visible_value',characters:ctx.value.length};
  }
  if (ctx.op === 'file-info') {
    const e=fileNode(ctx.selector);
    return {accept:e.accept,files:[...e.files].map(f=>({name:f.name,size:f.size}))};
  }
  if (ctx.op === 'file-click') {
    const e=fileNode(ctx.selector);
    if(e.files.length && !ctx.overwrite) throw Error('Existing file selection preserved');
    e.click(); return {status:'file_dialog_requested'};
  }
  if (ctx.op === 'cover-confirm') {
    const e=one(ctx.selector), d=e.closest('[role="dialog"]');
    if(!d || !visible(d) || !/封面|裁剪|图片/.test(d.innerText) ||
      !/^(确定|确认|完成|保存)$/.test(e.innerText.trim()) ||
      !(e.tagName==='BUTTON'||e.getAttribute('role')==='button'))
      throw Error('Not a cover-only dialog confirmation');
    e.click(); return {status:'cover_dialog_confirmed'};
  }
  if (ctx.op === 'evidence') {
    const nodes=[...document.querySelectorAll(ctx.selector)];
    if(nodes.length>1) throw Error('Ambiguous completion evidence');
    const e=nodes[0];
    if(!visible(e)) return {visible:false,matched:false};
    const text=String(e.innerText || e.textContent || '');
    const matched=ctx.pattern ? new RegExp(ctx.pattern).test(text) : true;
    return {visible:true,matched,text:text.slice(0,300),
      image:!!(e.tagName==='IMG' ? e.currentSrc : e.querySelector('img'))};
  }
  throw Error('Unsupported DOM operation');
}
