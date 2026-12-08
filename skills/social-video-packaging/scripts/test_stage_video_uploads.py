import contextlib, importlib.util, io, json, subprocess, tempfile, unittest
from pathlib import Path
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('stage', HERE/'stage_video_uploads.py')
stage=importlib.util.module_from_spec(spec);spec.loader.exec_module(stage)

class Browser:
    def __init__(self): self.operations=[]
    def select(self,job,open_missing=False): self.operations.append('select');return object()
    def dom(self,page,host,c):
        self.operations.append(c['op'])
        if c['op']=='inspect': return {'login_prompt':False,'files':[],'fields':[]}
        if c['op']=='evidence': return {'visible':True,'matched':True,'text':'上传完成'}
        if c['op']=='field': return {'status':'preserved_nonempty'}
        return {'status':'ok'}
    def upload(self,*a): self.operations.append('file-input');return 'file_input_set'
    def screenshot(self,*a): return None

class Tests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);(self.root/'clip.mp4').write_bytes(b'local-video-fixture')
        (self.root/'cover.png').write_bytes(b'local-cover-fixture')
        self.config={'video':'clip.mp4','platforms':{'wechat':{'cover':'cover.png','title':'已确认标题','description':'已确认描述','selectors':{'video':'#video','upload_ready':'#ready','title':'#title','description':'#description','cover':'#cover','cover_ready':'#cover-preview'}}}}
        self.manifest=self.root/'manifest.json';self.save()
    def save(self):self.manifest.write_text(json.dumps(self.config,ensure_ascii=False))
    def test_default_stage_is_local_only(self):
        with patch.object(stage,'make_browser',side_effect=AssertionError('Browser was contacted')),contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(stage.main(['stage',str(self.manifest)]),0)
        self.assertFalse((self.root/'upload-evidence').exists())
    def test_reference_only_blocks_live_stage_before_browser(self):
        self.config['reference_only']=True;self.save()
        with patch.object(stage,'make_browser',side_effect=AssertionError('Browser contacted')):
            with self.assertRaises(stage.StageError):stage.main(['stage',str(self.manifest),'--execute'])
    def test_false_string_cannot_enable_overwrite(self):
        self.config['platforms']['wechat']['overwrite_existing']='false';self.save()
        with self.assertRaises(stage.StageError):stage.load_plan(self.manifest)
    def test_video_hash_mismatch_rejected(self):
        self.config['video_sha256']='wrong';self.save()
        with self.assertRaises(stage.StageError):stage.load_plan(self.manifest)
    def test_external_upload_destination_rejected(self):
        self.config['platforms']['wechat']['url']='https://channels.weixin.qq.com.attacker.invalid/upload';self.save()
        with self.assertRaises(stage.StageError):stage.load_plan(self.manifest)
    def test_no_publish_cli_command(self):
        with contextlib.redirect_stderr(io.StringIO()),self.assertRaises(SystemExit) as cm:
            stage.main(['publish',str(self.manifest)])
        self.assertEqual(cm.exception.code,2)
    def test_missing_mapping_does_not_touch_browser(self):
        plan=stage.load_plan(self.manifest);job=plan['jobs'][0];job['selectors'].pop('cover_ready');b=Browser()
        with self.assertRaises(stage.StageError):stage.stage_one(b,plan,job,self.root)
        self.assertEqual(b.operations,[])
    def test_stage_stops_before_publication_and_keeps_fields(self):
        plan=stage.load_plan(self.manifest);b=Browser();r=stage.stage_one(b,plan,plan['jobs'][0],self.root)
        self.assertEqual(b.operations.count('file-input'),2)
        self.assertFalse(r['publish_action_performed']);self.assertFalse(r['actual_visual_review'])
        self.assertFalse(r['persistence_verified']);self.assertEqual(r['fields']['title']['status'],'preserved_nonempty')
        self.assertFalse(any('publish' in x or 'submit' in x for x in b.operations))
    def test_video_step_never_fills_or_changes_cover(self):
        plan=stage.load_plan(self.manifest);job=plan['jobs'][0]
        job['selectors']={k:v for k,v in job['selectors'].items() if k in ['video','upload_ready']}
        b=Browser();r=stage.stage_one(b,plan,job,self.root,step='video')
        self.assertEqual(b.operations.count('file-input'),1);self.assertNotIn('field',b.operations);self.assertNotIn('cover',r)
    def test_no_browser_launch_in_plan(self):
        with patch.object(stage.subprocess,'run',side_effect=AssertionError('Process launched')):
            r=stage.load_plan(self.manifest)
        self.assertEqual(r['mode'],'local_plan_only');self.assertFalse(r['jobs'][0]['overwrite'])
    def test_dom_refuses_buttons_and_preserves_text(self):
        # Exercise the actual JS guards with minimal DOM objects, not regex/source matching.
        runner=r'''
const fs=require('fs'),vm=require('vm'),assert=require('assert');
let clicks=0;
const nodes={
 '#publish':[{tagName:'BUTTON',type:'submit',innerText:'发布',click(){clicks++},getClientRects(){return[{}]},closest(){return{innerText:'封面',getClientRects(){return[{}]}}},getAttribute(){return null}}],
 '#title':[{tagName:'INPUT',type:'text',value:'用户已填标题',isContentEditable:false}],
 '#ambiguous':[{tagName:'INPUT',type:'file'},{tagName:'INPUT',type:'file'}]
};
const op=vm.runInNewContext('('+fs.readFileSync(process.argv[1],'utf8')+')',{document:{querySelectorAll:s=>nodes[s]||[]},RegExp});
assert.throws(()=>op({op:'file-click',selector:'#publish'}),/file input/);
assert.throws(()=>op({op:'file-info',selector:'#ambiguous'}),/Expected one/);
assert.throws(()=>op({op:'cover-confirm',selector:'#publish'}),/cover-only/);
assert.throws(()=>op({op:'publish'}),/Unsupported/);
assert.equal(op({op:'field',selector:'#title',value:'替换标题',overwrite:false}).status,'preserved_nonempty');
assert.equal(nodes['#title'][0].value,'用户已填标题');assert.equal(clicks,0);
'''
        subprocess.run(['node','-e',runner,str(HERE/'stage_upload_dom.js')],check=True,capture_output=True,text=True)

if __name__=='__main__':unittest.main()
