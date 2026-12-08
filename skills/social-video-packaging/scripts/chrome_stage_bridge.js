/* macOS Chrome bridge. Uses PID, not the last registered Chrome application. */
ObjC.import('ScriptingBridge'); ObjC.import('Foundation');
function run(args) {
  var c=JSON.parse(args[0]), pid=Number(c.pid);
  if(!Number.isInteger(pid)||pid<=0) throw Error('An explicit Chrome PID is required');
  var app=$.SBApplication.applicationWithProcessIdentifier(pid);
  var se=Application('System Events');
  function windows(){return app.valueForKey('windows');}
  function win(){return windows().objectAtIndex(Number(c.window||0));}
  function tab(){return win().valueForKey('tabs').objectAtIndex(Number(c.tab));}
  function focus(){se.processes.whose({unixId:pid})[0].frontmost=true;
    win().setValueForKey($(Number(c.tab)+1),'activeTabIndex');delay(.25);}
  if(c.op==='list') {
    var out=[],ws=windows();
    for(var i=0;i<ws.count;i++) {
      var ts=ws.objectAtIndex(i).valueForKey('tabs');
      for(var j=0;j<ts.count;j++){var t=ts.objectAtIndex(j);
        out.push({window:i,tab:j,title:ObjC.unwrap(t.valueForKey('title')),
          url:ObjC.unwrap(t.valueForKey('URL')).split('?')[0].split('#')[0]});}
    }return JSON.stringify(out);
  }
  if(c.op==='open') {
    if(!/^https:\/\//.test(c.url)) throw Error('HTTPS page required');
    se.processes.whose({unixId:pid})[0].frontmost=true;delay(.25);
    se.keystroke('t',{using:'command down'});delay(.25);
    var w=windows().objectAtIndex(0),ts=w.valueForKey('tabs');
    var ix=Number(ObjC.unwrap(w.valueForKey('activeTabIndex')))-1;
    ts.objectAtIndex(ix).setValueForKey($(c.url),'URL');
    return JSON.stringify({window:0,tab:ix});
  }
  if(c.op==='dom') {
    var u=ObjC.unwrap(tab().valueForKey('URL'));
    var host=u.replace(/^https:\/\//,'').split('/')[0].split(':')[0];
    if(u.indexOf('https://')!==0||host!==c.host) throw Error('Unexpected browser origin');
    var file=$.NSString.stringWithContentsOfFileEncodingError($(c.domFile),$.NSUTF8StringEncoding,null);
    if(!file) throw Error('Missing shared DOM helper');
    var expression='JSON.stringify(('+ObjC.unwrap(file)+')('+JSON.stringify(c.context)+'))';
    return ObjC.unwrap(tab().performSelectorWithObject($.NSSelectorFromString('executeJavascript:'),$(expression)));
  }
  if(c.op==='choose-file') {
    focus();var proc=se.processes.whose({unixId:pid})[0],found=false;
    for(var k=0;k<25;k++) {if(proc.windows().some(function(w){return w.sheets().length>0;})){found=true;break;}delay(.2);}
    if(!found) throw Error('No native file chooser sheet; no path was pasted');
    ObjC.import('AppKit');var pb=$.NSPasteboard.generalPasteboard;
    pb.clearContents;pb.setStringForType($(c.path),$.NSPasteboardTypeString);
    se.keystroke('g',{using:['command down','shift down']});delay(.3);
    se.keystroke('v',{using:'command down'});se.keyCode(36);delay(.6);
    se.keyCode(36);delay(.5);return JSON.stringify({status:'file_path_chosen'});
  }
  if(c.op==='focus'){focus();return JSON.stringify({status:'focused'});}
  throw Error('Unsupported bridge operation');
}
