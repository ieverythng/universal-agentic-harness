// Dimensional interpretation of a declared NAO frame. All geometry is display-only.
(() => {
  const colors = ['#75cfff', '#9fe4a0', '#d6a8ff', '#ffbd83'];
  const layers = ['AB0 points', 'AB1 paths', 'AB2 surfaces', 'AB3 envelope'];
  const family = 'Illustrative AB3 envelope';
  const svgNS = 'http://www.w3.org/2000/svg';
  // BEGIN GENERATED REVISION ENCODINGS
  const revisionEncodings={"schema":"uah.o2.revision-text-encoding.v1","study_sha256":"30247904305d2d2b6e5df12a1f82de410f55410fdf4f5923ae00f054e84b6f6d","history_sha256":"eb8bd00c4faee7a49d32fae471bebf3403169ef6a690fbe1fc8ee86843f6b91a","owner_registry_source":{"repository":"nao-ros4hri-bridge","revision":"81b14ef1fa5fc795f46aad90f022e8fbd38e2472","path":"docs/architecture/ab_registry_input.json"},"model":{"name":"Xenova/all-MiniLM-L6-v2","revision":"751bff37182d3f1213fa05d7196b954e230abad9","model_sha256":"afdb6f1a0e45b715d0bb9b11772f032c399babd23bfc31fed1c170afc848bdb1","tokenizer_sha256":"da0e79933b9ed51798a3ae27893d3c5fa4a201126cef75586296df9b4d2c62a0","numpy":"2.5.5","onnxruntime":"1.32.0","tokenizers":"0.23.3","pooling":"masked mean; L2 normalized","provider":"CPUExecutionProvider","threads":1},"projection":{"method":"original 24-anchor PCA and O(3) similarity fit; no refit for proposals","calibration_ids":["/planner/dialogue_act","bring_object","dispatch_attention_control","dispatch_motion_control","dispatch_navigation_control","dispatch_walk_segment","estimate_navigation_path","inspect_area","look_at","observe_attention_settled","observe_motion_settled","perform_motion","place_object","prepare_grounded_summary","read_scene_summary","resolve_attention_target","resolve_navigation_goal","resolve_target_reference","scan","select_scan_pattern","validate_motion_payload","validate_navigation_request","walk_to","wave_at"],"holdout_ids":["/scene/summary","confirm_target_visibility","dispatch_scan_motion","emit_planner_dialogue_act","find_object","navigate_to","navigate_with_recovery","pick_object","report_result","verify_evidence_payload","wait_for_perception","wave_greet"],"original_pc_max_abs_error":4.88529403173954e-07,"original_aligned_max_abs_error":4.968612625777524e-07},"revisions":[{"id":"ab_nao_frame_v1.0","registry_sha256":"d281dca5f52c15859622edcffc94e807a489491a1227f46236eaba3ce7430460","patch":null,"patch_sha256":null,"declared_objects":47,"measured_original_texts":36,"changed_original_text_ids":[],"max_vector_l2_delta_vs_rerun_v1_0":0.0,"new_text_ids":[]},{"id":"ab_nao_frame_v1.1","registry_sha256":"640fb85861f9e03eb2e52d7d94bda9580641fa3a3b65498c975d452597f1c2fa","patch":"bring-object-ab2.patch","patch_sha256":"97fd4d738ada09655256f87a7dcded05a21a6d1dffb255de50c2337f033af3fa","declared_objects":47,"measured_original_texts":36,"changed_original_text_ids":[],"max_vector_l2_delta_vs_rerun_v1_0":0.0,"new_text_ids":[]},{"id":"ab_nao_frame_v1.2","registry_sha256":"0b0ae7d06defb869e5a2e1795e85b4e0008e2e4834655443fe68b6b9d48846df","patch":"inspect-area-ab2.patch","patch_sha256":"81a54fcd3bf68cce4eed98309802132d8a4be53486ff7362a2e512d60964e7bb","declared_objects":47,"measured_original_texts":36,"changed_original_text_ids":[],"max_vector_l2_delta_vs_rerun_v1_0":0.0,"new_text_ids":[]},{"id":"ab_nao_frame_v1.2+placement-proposal","registry_sha256":"5f9804a2eedeb3a8f2ca3b0a74d773cfbdbdc837adc538476d2163484c9373e1","patch":"place-object-children.patch","patch_sha256":"c1aabc1884a654774cec90eceaccac52df76156adf268d9485dafc384d89b94a","declared_objects":50,"measured_original_texts":36,"changed_original_text_ids":[],"max_vector_l2_delta_vs_rerun_v1_0":0.0,"new_text_ids":["verify_object_held","resolve_destination_reference","dispatch_place_control"]}],"placement_proposals":[{"id":"verify_object_held","text":"verify object held. the fake placement precondition reports when no object is held","text_sha256":"50c509c95da7a75d498436175388f598c39ab7e2c92fc55adfc8f2c87a90c3d2","pc":[-0.057799,0.160751,-0.021153],"aligned":[-0.141358,-0.041858,0.010533],"neighbors":[{"id":"place_object","cosine":0.45927},{"id":"validate_motion_payload","cosine":0.35429},{"id":"find_object","cosine":0.34963}],"kind":"primitive","effects":["the fake placement precondition reports when no object is held"],"proposal_graph_coordinate":[-0.96607,-0.527461,-2.116923]},{"id":"resolve_destination_reference","text":"resolve destination reference. the requested destination is normalized and checked for availability before simulated placement","text_sha256":"9fd4d9cb16f0b09201a229062de34191e56995b326832d38024af7482cc616f9","pc":[-0.229126,0.293936,0.186653],"aligned":[-0.620851,-0.575116,0.471018],"neighbors":[{"id":"place_object","cosine":0.51211},{"id":"bring_object","cosine":0.42505},{"id":"resolve_navigation_goal","cosine":0.42192}],"kind":"primitive","effects":["the requested destination is normalized and checked for availability before simulated placement"],"proposal_graph_coordinate":[-0.96607,-0.527461,-2.116923]},{"id":"dispatch_place_control","text":"dispatch place control. a placement request is routed to the configured fake place_object action endpoint","text_sha256":"6b279180f1dc2d7dd4880b67bd9e176fcc13d6a29804cb253a229a4edd169615","pc":[-0.170912,0.072748,0.053961],"aligned":[-0.124667,-0.490451,-0.085033],"neighbors":[{"id":"place_object","cosine":0.47865},{"id":"dispatch_motion_control","cosine":0.41822},{"id":"validate_motion_payload","cosine":0.41112}],"kind":"primitive","effects":["a placement request is routed to the configured fake place_object action endpoint"],"proposal_graph_coordinate":[-0.96607,-0.527461,-2.116923]}]};
  // END GENERATED REVISION ENCODINGS

  function make(tag, text, parent) {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    if (parent) parent.append(node);
    return node;
  }

  function vector(tag, attributes, parent) {
    const node = document.createElementNS(svgNS, tag);
    for (const [key, value] of Object.entries(attributes)) node.setAttribute(key, value);
    parent.append(node);
    return node;
  }

  // Match equal fractions of polyline length, rather than assuming equal child counts.
  function samplePath(vertices, count) {
    if (vertices.length < 2) return [];
    const distances = [0];
    for (let i = 1; i < vertices.length; i++) {
      const d = Math.hypot(...vertices[i].map((value, j) => value - vertices[i-1][j]));
      distances.push(distances[i - 1] + d);
    }
    const length = distances[distances.length-1];
    if (!length) return [];
    return Array.from({length: count}, (_, i) => {
      const target = length * i / (count - 1);
      let end = 1;
      while (end < distances.length-1 && distances[end] <= target) end++;
      const span = distances[end] - distances[end-1];
      const t = span ? (target - distances[end-1]) / span : 1;
      return vertices[end-1].map((value, j) => value + t * (vertices[end][j] - value));
    });
  }

  // The alternative planner frame uses declared skills as its member sites.
  // Native macro surfaces use a different construction from their primitive rails.
  function plannerRegionFor(catalog, compositions, positions, id) {
    const composition = compositions?.[id];
    if (catalog[id]?.ab_level !== 1 || !composition || composition.members.length < 3) return;
    const vertices = composition.members.map(member => positions?.[member]);
    if (!vertices.every(p => Array.isArray(p) && p.length === 3 && p.every(Number.isFinite)) || !Array.isArray(composition.center) || composition.center.length!==3 || !composition.center.every(Number.isFinite)) return;
    return { members: composition.members, vertices, center: composition.center };
  }


  // Incremental convex hull. Reject collapsed or numerically inconsistent input.
  function convexHull(input) {
    const sub=(a,b)=>a.map((v,i)=>v-b[i]);
    const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
    const dot=(a,b)=>a.reduce((n,v,i)=>n+v*b[i],0);
    if(!input.every(p=>Array.isArray(p)&&p.length===3&&p.every(Number.isFinite)))return null;
    const extent=Math.max(0,...input.flatMap((p,i)=>input.slice(0,i).map(q=>Math.hypot(...sub(p,q)))));
    if(!extent)return null;
    const eps=extent*1e-8, vertices=[];
    for(const p of input)if(!vertices.some(q=>Math.hypot(...sub(p,q))<=eps))vertices.push(p);
    if(vertices.length<4)return null;
    const a=0;
    let b=-1,c=-1,d=-1,best=0;
    vertices.forEach((p,i)=>{const v=Math.hypot(...sub(p,vertices[a]));if(v>best){best=v;b=i}});
    const line=sub(vertices[b],vertices[a]);best=0;
    vertices.forEach((p,i)=>{const v=Math.hypot(...cross(line,sub(p,vertices[a])))/extent;if(v>best){best=v;c=i}});
    if(best<=eps)return null;
    const normal=cross(line,sub(vertices[c],vertices[a])),norm=Math.hypot(...normal);best=0;
    vertices.forEach((p,i)=>{const v=Math.abs(dot(normal,sub(p,vertices[a])))/norm;if(v>best){best=v;d=i}});
    if(best<=eps)return null;
    const seed=[a,b,c,d],inside=[0,1,2].map(k=>seed.reduce((n,i)=>n+vertices[i][k],0)/4);
    function oriented(i,j,k) {
      const n=cross(sub(vertices[j],vertices[i]),sub(vertices[k],vertices[i]));
      if(Math.hypot(...n)<=eps*extent)return null;
      return dot(n,sub(inside,vertices[i]))>0?[i,k,j]:[i,j,k];
    }
    let faces=[[a,b,c],[a,d,b],[a,c,d],[b,d,c]].map(f=>oriented(...f));
    for(let p=0;p<vertices.length;p++) {
      if(seed.includes(p))continue;
      const visible=faces.filter(([i,j,k])=>{
        const n=cross(sub(vertices[j],vertices[i]),sub(vertices[k],vertices[i]));
        return dot(n,sub(vertices[p],vertices[i]))>eps*Math.hypot(...n);
      });
      if(!visible.length)continue;
      const edges=new Map();
      for(const f of visible)for(let i=0;i<3;i++) {
        const x=f[i],y=f[(i+1)%3],key=[x,y].sort((u,v)=>u-v).join('/');
        if(edges.has(key))edges.delete(key);else edges.set(key,[x,y]);
      }
      const removed=new Set(visible);faces=faces.filter(f=>!removed.has(f));
      for(const [x,y] of edges.values()){const f=oriented(x,y,p);if(!f)return null;faces.push(f)}
    }
    const counts=new Map();
    for(const [i,j,k] of faces) {
      const n=cross(sub(vertices[j],vertices[i]),sub(vertices[k],vertices[i]));
      if(vertices.some(p=>dot(n,sub(p,vertices[i]))>eps*Math.hypot(...n)*2))return null;
      for(const [x,y] of [[i,j],[j,k],[k,i]]){const key=[x,y].sort((u,v)=>u-v).join('/');counts.set(key,(counts.get(key)||0)+1)}
    }
    if([...counts.values()].some(count=>count!==2))return null;
    return {vertices,faces};
  }

  // A history record is descriptive data, and only applies after it matches the
  // exact frozen study and the linear registry lineage.
  async function loadFrameHistory(data) {
    const catalog=data.catalog||{};
    const baseLevels=Object.fromEntries(Object.entries(catalog).map(([id,obj])=>[id,obj.ab_level]));
    const fallback=message=>({verified:false,message,revisions:[{id:'Pinned catalog',parent:null,status:'pinned',registry_sha256:null,changes:[],levels:baseLevels}]});
    const element=document.getElementById('frame-history');
    if(!element)return fallback('Version history is unavailable; showing the pinned catalog.');
    try {
      const record=JSON.parse(element.textContent), study=document.getElementById('study');
      if(!study || !globalThis.crypto?.subtle || !/^[a-f0-9]{64}$/.test(record.study_sha256||''))throw new Error('Study hash cannot be verified.');
      const hash=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(study.textContent));
      const digest=Array.from(new Uint8Array(hash),x=>x.toString(16).padStart(2,'0')).join('');
      if(digest!==record.study_sha256)throw new Error('History does not match the embedded study.');
      if(!Array.isArray(record.revisions)||!record.revisions.length)throw new Error('History has no revisions.');
      const expectedBase=new Set(Object.values(catalog).map(obj=>obj.registry_version));
      let previous=null,levels={...baseLevels};const ids=new Set(),revisions=[];
      for(const [i,entry] of record.revisions.entries()){
        if(!entry || typeof entry.id!=='string' || !entry.id || ids.has(entry.id) || entry.parent!==previous || !/^[a-f0-9]{64}$/.test(entry.registry_sha256||'') || !Array.isArray(entry.changes) || entry.status!==(i===0?'pinned':'preview'))throw new Error('Invalid revision lineage.');
        if(i===0 && (entry.changes.length || expectedBase.size!==1 || !expectedBase.has('sha256:'+entry.registry_sha256)))throw new Error('Pinned registry does not match the study.');
        const seen=new Set();levels={...levels};
        for(const change of entry.changes){
          if(!change || !Object.hasOwn(catalog,change.object_id) || seen.has(change.object_id) || levels[change.object_id]!==change.from_level || !Number.isInteger(change.to_level) || change.to_level<0 || change.to_level>3 || typeof change.reason!=='string' || typeof change.patch!=='string' || !/^[a-zA-Z0-9_.-]+\.patch$/.test(change.patch))throw new Error('Invalid object change.');
          seen.add(change.object_id);levels[change.object_id]=change.to_level;
        }
        ids.add(entry.id);previous=entry.id;revisions.push({...entry,levels});
      }
      return {verified:true,message:'Verified against the frozen study; previews do not change runtime authority.',study_sha256:digest,revisions};
    } catch(error) { return fallback('Version history unavailable: '+(error?.message||'invalid record')); }
  }

  async function initialize() {
    const host=document.getElementById('combined-host');
    if (!host) return;
    const data = JSON.parse(document.getElementById('study').textContent);
    const frameHistory=await loadFrameHistory(data);
    const historyElement=document.getElementById('frame-history');
    let historyDigest='';
    if(globalThis.crypto?.subtle && historyElement) {
      const bytes=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(historyElement.textContent));
      historyDigest=Array.from(new Uint8Array(bytes),byte=>byte.toString(16).padStart(2,'0')).join('');
    }
    const revisionRecords=revisionEncodings.revisions || [];
    const encodingCompatible=frameHistory.verified && historyDigest===revisionEncodings.history_sha256 && frameHistory.study_sha256===revisionEncodings.study_sha256 &&
      frameHistory.revisions.length===3 && frameHistory.revisions.every((entry,i)=>
        revisionRecords[i]?.id===entry.id && revisionRecords[i]?.registry_sha256===entry.registry_sha256) &&
      Array.isArray(revisionEncodings.placement_proposals) && revisionEncodings.placement_proposals.length===3 &&
      revisionEncodings.placement_proposals.every(entry=>
        ['pc','aligned'].every(key=>Array.isArray(entry[key]) && entry[key].length===3 && entry[key].every(Number.isFinite)));
    const proposalById=new Map((encodingCompatible?revisionEncodings.placement_proposals:[]).map(entry=>[entry.id,entry]));
    let showProposal=false;
    document.getElementById('atlas-loading')?.remove();
    const sheet = make('style', `
      #dimensional-atlas{color:#edf4f1;background:#142125;border:1px solid #536c72;border-radius:12px;width:100%;padding:clamp(12px,1.5vw,18px)}
      #dimensional-atlas .dv-neighbors{list-style:none;padding:0}
      #dimensional-atlas .dv-neighbors button{margin:.18rem 0;padding:.35rem .55rem;text-align:left;overflow-wrap:anywhere}
      #dimensional-atlas .dv-heading,#dimensional-atlas .dv-controls{display:flex;align-items:center;gap:.6rem;flex-wrap:wrap}
      #dimensional-atlas .dv-heading{justify-content:space-between}
      #dimensional-atlas h2{font:500 clamp(22px,2vw,27px)/1.1 Georgia,serif}
      #dimensional-atlas p{margin:.5rem 0;color:#c1d2cf}
      #dimensional-atlas .dv-controls{margin:.55rem 0}
      #dimensional-atlas .dv-advanced{margin:.35rem 0 .55rem}
      #dimensional-atlas .dv-advanced summary{color:#a9dcca;cursor:pointer}
      #dimensional-atlas .dv-advanced summary:focus-visible{outline:2px solid #ffe2aa;outline-offset:2px}
      #dimensional-atlas .dv-preview-legend{display:flex;gap:.45rem;align-items:center;flex-wrap:wrap;margin:.4rem 0 .8rem;color:#d5bddd;font-size:13px}
      #dimensional-atlas .dv-preview-legend button{border-color:#c28fba;color:#f5d2eb;padding:4px 8px}
      #dimensional-atlas .dv-controls button[aria-pressed="true"]{background:#263b3f;color:#f7faf7;border:2px solid var(--dv-color)}
      #dimensional-atlas .dv-controls button[aria-pressed="false"]{background:#182728;color:#9baead;border:2px dashed #496166}
      #dimensional-atlas .dv-grid{display:grid;grid-template-columns:minmax(0,2fr) minmax(14rem,1fr);gap:12px;align-items:start}
      #dimensional-atlas .dv-history{max-height:24rem;overflow:auto;border:1px solid #436065;border-radius:6px;padding:.65rem;margin:.75rem 0}
      #dimensional-atlas .dv-history:focus-visible{outline:2px solid #ffe2aa}
      #dimensional-atlas .dv-picture,#dimensional-atlas .dv-inspector{background:#101c20;border:1px solid #3c545b;border-radius:8px;padding:10px}
      #dimensional-atlas .dv-picture > svg{display:block;width:100%;height:auto;touch-action:none;cursor:grab}
      #dimensional-atlas .dv-picture > svg:focus-visible{outline:2px solid #ffe2aa}
      @media(min-width:721px){#dimensional-atlas .dv-picture{position:sticky;top:12px}}
      #dimensional-atlas button:disabled{opacity:.45;cursor:default}
      #dimensional-atlas .dv-inspector label{display:block;margin-bottom:.7rem}
      #dimensional-atlas .dv-inspector input{display:block;width:100%;padding:7px 10px;margin-top:.4rem}
      #dimensional-atlas .dv-inspector select{display:block;max-width:100%;width:100%;margin:.5rem 0}
      #dimensional-atlas .dv-inspector ul{padding-left:1.1rem;overflow-wrap:anywhere}
      #dimensional-atlas small{color:#aabfbc}
      @media(max-width:720px){#dimensional-atlas .dv-grid{grid-template-columns:1fr}}
    `, document.head);
    sheet.dataset.feature = 'dimensional-atlas';
    const dialog = make('section', undefined, host);
    dialog.id = 'dimensional-atlas';
    dialog.setAttribute('aria-labelledby','dimensional-title');
    const heading = make('div',undefined,dialog);
    heading.className = 'dv-heading';
    make('h2','Frame & encoder',heading).id = 'dimensional-title';
    if (!data.dimensional) {
      make('p','The dimensional frame data are unavailable in this study.',dialog);
      return;
    }

    const {points, curves, zones, directPrimitives = {}} = data.dimensional;
    const catalog = data.catalog;
    const zoneIds = Object.keys(zones);
    const all = data.fullLayout;
    const measured = new Map(data.nodes.map(node => [node.id, node]));
    const supplemental = new Set(all?.supplemental || []);
    const groups=data.encoderGroups;
    const groupOf=new Map();
    for(const [index,ids] of (groups?.groups || []).entries()){
      for(const id of ids)groupOf.set(id,index);
    }
    const groupInk=index=>'hsl('+((index*137.5+320)%360)+' 80% 75%)';
    const registryEdges = Object.entries(catalog).flatMap(([id,item]) =>
      item.decomposes_to.map(edge => [id,edge.object_id]));
    function makeRails(paths, positions) {
      return Object.fromEntries(Object.entries(paths).map(([id,members]) => {
        const coordinates = members.map(key => positions[key]);
        return [id, coordinates.every(Boolean) ? samplePath(coordinates,19) : []];
      }));
    }
    const sheetRails = makeRails(curves, points);
    const registryRails = all ? makeRails(all.paths,all.positions) : {};

    let registryEnvelope=false;
    const contextTitle=make('p','Primitives anchor skill paths. Pairs of paths span macro surfaces. The AB3 convex hull is an illustrative geometric envelope.',dialog);
    const toolbar = make('div',undefined,dialog);
    toolbar.className = 'dv-controls';
    const controls = make('div',undefined,dialog);
    controls.className='dv-controls';
    function choice(label, options, parent) {
      const select=make('select',undefined,make('label',label+' ',parent));
      select.setAttribute('aria-label',label);
      for(const [text,value] of options) select.add(new Option(text,value));
      return select;
    }
    const system = choice('Coordinates',[
      ['Graph + aligned encoder','registry'],['Encoder PCs (unaligned)','pc'],['Schematic sheets','sheet']
    ],toolbar);
    system.options[0].disabled=!all;
    system.value=all?'registry':'sheet';
    const revision=choice('Frame revision',frameHistory.revisions.map(entry=>[
      entry.id.replace(/^ab_nao_frame_/,'')+' · '+entry.status,entry.id
    ]),toolbar);
    revision.value=frameHistory.revisions[frameHistory.revisions.length-1].id;
    const historyStatus=make('small',frameHistory.verified?'Verified':'History unavailable',toolbar);
    historyStatus.setAttribute('role','status');historyStatus.setAttribute('aria-label',frameHistory.message);historyStatus.title=frameHistory.message;
    function selectedRevision() {
      return frameHistory.revisions.find(entry=>entry.id===revision.value) || frameHistory.revisions[0];
    }
    function isCorrected(id) {
      return Object.hasOwn(catalog,id) && selectedRevision().levels[id]!==catalog[id].ab_level;
    }
    function displayLevel(id) {
      if(id===family)return 3;
      if(proposalVisible() && proposalById.has(id))return 0;
      return selectedRevision().levels[id];
    }
    revision.onchange=()=>refreshMenu();
    const projection=choice('View',[
      ['Orbit 3D','3d'],['XY plane','xy'],['XZ plane','xz'],['YZ plane','yz']
    ],toolbar);
    const label = make('label','Region ',toolbar);
    const region = make('select',undefined,label);
    region.setAttribute('aria-label','Region');
    region.add(new Option('Both macro zones','all'));
    for (const id of zoneIds) region.add(new Option(id,id));
    const fullOption=new Option('Entire NAO frame','full');
    fullOption.disabled=!all;
    region.add(fullOption);
    region.value=all?'full':'all';
    const isRegistry=()=>system.value==='registry';
    const isPc=()=>system.value==='pc';
    const enabled = [true,true,true,true];
    const toggles = layers.map((name, i) => {
      const button = make('button',name,controls);
      button.type = 'button';
      button.style.setProperty('--dv-color',colors[i]);
      button.setAttribute('aria-pressed','true');
      button.onclick = () => {
        if(i===3 && isRegistry())registryEnvelope=!registryEnvelope;
        else enabled[i]=!enabled[i];
        button.setAttribute('aria-pressed',String(i===3 && isRegistry()?registryEnvelope:enabled[i]));
        refreshMenu();
      };
      return button;
    });
    const advanced=make('details',undefined,dialog);advanced.className='dv-advanced';
    make('summary','More layers & diagnostics',advanced);
    const overlayChoices = make('div',undefined,advanced);
    overlayChoices.className='dv-controls';
    const overlay={ axes:true, geometry:true, edges:true, encoder:true, residual:false, neighbors:true, groups:false, unknown:true, focus:false, planner:true, history:true };
    function overlayToggle(key,title,ink,parent=overlayChoices) {
      const button=make('button',title,parent);
      button.type='button';
      button.style.setProperty('--dv-color',ink);
      button.setAttribute('aria-pressed',String(overlay[key]));
      button.onclick=()=>{
        overlay[key]=!overlay[key];
        button.setAttribute('aria-pressed',String(overlay[key]));
        refreshMenu();
      };
      return button;
    }
    overlayToggle('history','Object history','#b9d8fb');
    overlayToggle('focus','Focus selection','#fff2ad');
    overlayToggle('axes','Axes & ticks','#bbc9c9');
    const geometry=overlayToggle('geometry','Composition geometry','#d6a8ff',controls);
    const plannerToggle=overlayToggle('planner','Planner AB2 region','#f5a5cf',controls);
    const links=overlayToggle('edges','Registry edges','#a5bdcb');
    const encoder=overlayToggle('encoder','Aligned encoder','#ffbb8f',controls);
    const residual=overlayToggle('residual','Residuals','#f5bd8b');
    const neighborhood=overlayToggle('neighbors','Encoder neighbors','#f5e66c');
    const groupToggle=overlayToggle('groups','Encoder groups','#f0aff1');
    const unknown=overlayToggle('unknown','Unknown level','#d4dce1');
    const proposalButton=make('button','Placement text proposal',controls);
    proposalButton.type='button';proposalButton.style.setProperty('--dv-color','#ffdd91');
    proposalButton.setAttribute('aria-pressed','false');
    proposalButton.onclick=()=>{showProposal=!showProposal;refreshMenu()};
    function proposalVisible() {
      return encodingCompatible && showProposal && revision.value==='ab_nao_frame_v1.2' &&
        region.value==='full' && system.value!=='sheet';
    }
    const encodingStatus=make('p','',dialog);
    encodingStatus.setAttribute('role','status');
    encodingStatus.setAttribute('aria-label','Revision text encoding provenance');
    const encodingProvenance=make('details',undefined,dialog);
    make('summary','Text encoding provenance and limits',encodingProvenance);
    make('p','Frozen encoder: Xenova/all-MiniLM-L6-v2 revision 751bff37182d3f1213fa05d7196b954e230abad9; quantized ONNX on CPU, masked mean pooling and L2 normalization. Model SHA-256 '+revisionEncodings.model.model_sha256+'; tokenizer SHA-256 '+revisionEncodings.model.tokenizer_sha256+'.',encodingProvenance);
    make('p','The 24 calibration texts determine PCA and the O(3) similarity alignment. Rerun pinned coordinates reproduce the stored 3-D values to rounding precision; the original full vectors were not retained. New proposal texts use those fixed transforms. Text similarity and projected encoder positions are descriptive, not graph positions or acting-model activations.',encodingProvenance);
    const recordsLink=make('a','Revision vectors, hashes and coverage',encodingProvenance);recordsLink.href='revision-encodings.json';
    const generatorLink=make('a',' · Reproduction generator',encodingProvenance);generatorLink.href='generate_revision_encodings.py';
    const previewLegend=make('div',undefined,heading);previewLegend.className='dv-preview-legend';previewLegend.setAttribute('role','group');previewLegend.setAttribute('aria-label','Visible corrected AB2 previews');
    const grid = make('div',undefined,dialog);
    grid.className = 'dv-grid';
    const picture = make('div',undefined,grid);
    picture.className = 'dv-picture';
    const svg = vector('svg',{viewBox:'0 0 640 440',tabindex:0,role:'img',
      'aria-label':'Dimensional AB map. Drag or use the arrow keys to orbit. Use the object menu to inspect a primitive, skill, macro or illustrative envelope.'},picture);
    const camera = make('div',undefined,picture);
    camera.className = 'dv-controls';
    let yaw=-.54,pitch=.4,targetYaw=yaw,targetPitch=pitch,zoom=1,targetZoom=1,panX=0,panY=0,targetPanX=0,targetPanY=0,drag,moved,frame=0,lastFrame=0;
    const reduced=window.matchMedia('(prefers-reduced-motion: reduce)');
    function halt() { cancelAnimationFrame(frame);frame=0;lastFrame=0; }
    function scheduleCamera(){
      if(reduced.matches){halt();yaw=targetYaw;pitch=targetPitch;zoom=targetZoom;panX=targetPanX;panY=targetPanY;draw()}
      else if(!frame){lastFrame=0;frame=requestAnimationFrame(animate)}
    }
    function magnify(factor,anchor) {
      const next=Math.max(.5,Math.min(4,targetZoom*factor)),ratio=next/targetZoom;
      if(anchor) {
        targetPanX=(1-ratio)*(anchor.x-320)+ratio*targetPanX;
        targetPanY=(1-ratio)*(anchor.y-211)+ratio*targetPanY;
      }
      targetZoom=next;scheduleCamera();
    }
    function setView(azimuth,elevation) {
      projection.value='3d';targetYaw=azimuth;targetPitch=elevation;scheduleCamera();
    }
    for (const [name,action] of [['−',()=>magnify(1/1.12)],['+',()=>magnify(1.12)],
      ['Front',()=>setView(0,0)],['Side',()=>setView(Math.PI/2,0)],['Top',()=>setView(0,Math.PI/2)],
      ['Reset view',()=>{projection.value='3d';targetYaw=-.54;targetPitch=.4;targetZoom=1;targetPanX=targetPanY=0;scheduleCamera();}]]) {
      const btn=make('button',name,camera); btn.type='button'; btn.onclick=action;
      if (name==='+' || name==='−') btn.setAttribute('aria-label',name==='+'?'Zoom in':'Zoom out');
    }
    const envelopeStatus=make('small','',picture);
    envelopeStatus.setAttribute('role','status');
    envelopeStatus.style.display='block';
    const axisKey=make('small','',picture);
    const inspector = make('div',undefined,grid);
    inspector.className = 'dv-inspector';
    const find=make('input',undefined,make('label','Search objects ',inspector));
    find.type='search';find.placeholder='Name or declared effect';find.style.maxWidth='100%';
    const objectLabel = make('label','Inspect object',inspector);
    const object = make('select',undefined,objectLabel);
    object.setAttribute('aria-label','Inspect object');
    find.setAttribute('aria-label','Search objects');
    const detail = make('div',undefined,inspector);
    const traceNote = make('small','Trace coverage: no timestamped AB1 activations in this capture. Curves follow catalog order for illustration. Surface interiors interpolate between paths; the envelope is hypothetical.',dialog);
    traceNote.style.display='block'; traceNote.style.marginTop='.8rem';

    function current() {
      const full = region.value==='full';
      const macros = full || region.value==='all' ? zoneIds : [region.value];
      const skills = full ? Object.keys(all.paths) : [...new Set(macros.flatMap(id=>zones[id]))];
      const direct = macros.flatMap(id=>directPrimitives[id] || []);
      const atoms = full ? Object.keys(catalog).filter(id=>catalog[id].ab_level===0) :
        [...new Set([...skills.flatMap(id=>curves[id]),...direct])];
      const ids = full ? Object.keys(all.positions) : [...new Set([...macros,...skills,...atoms])];
      return {full,macros,skills,atoms,ids};
    }


    const envelopeCache=new Map();
    function envelopeForScene() {
      const key=JSON.stringify([system.value,region.value,revision.value,enabled[2],overlay.geometry,overlay.planner]);
      if(envelopeCache.has(key))return envelopeCache.get(key);
      const unavailable=reason=>({ok:false,reason});
      let result;
      if(isPc())result=unavailable('unaligned encoder PCs do not show composition surfaces.');
      else if(!enabled[2] || (isRegistry()&&!overlay.geometry))result=unavailable('AB2 composition surfaces are hidden.');
      else {
        const {full,macros}=current(),reg=isRegistry(),rails=reg?registryRails:sheetRails,paths=reg?all.paths:curves,positions=reg?all.positions:points;
        const members=[],vertices=[];
        for(const id of macros) {
          const pair=(zones[id]||[]).map(skill=>rails[skill]);
          if(displayLevel(id)===2 && pair.length===2 && pair.every(rail=>rail?.length)) {
            members.push(id);
            // Samples and strip faces are convex combinations of these path vertices.
            vertices.push(...zones[id].flatMap(skill=>paths[skill].map(key=>positions[key])));
          }
        }
        if(reg&&full&&overlay.planner)for(const id of Object.keys(data.plannerCompositions||{})) {
          if(!isCorrected(id)||displayLevel(id)!==2)continue;
          const patch=plannerRegionFor(catalog,data.plannerCompositions,positions,id);
          if(patch){members.push(id);vertices.push(...patch.vertices,patch.center)}
        }
        const hull=members.length>=2?convexHull(vertices):null;
        result=hull?{ok:true,members,...hull}:unavailable(members.length<2?'fewer than two eligible AB2 surfaces are visible.':'surfaces are degenerate, coplanar, or numerically unstable.');
      }
      envelopeCache.set(key,result);return result;
    }

    function syncControls() {
      const {macros,full}=current(), reg=isRegistry(), raw=isPc();
      const envelope=envelopeForScene();
      toggles[3].disabled=!envelope.ok;
      toggles[3].setAttribute('aria-pressed',String(envelope.ok && (reg?registryEnvelope:enabled[3])));
      toggles[3].title=envelope.ok?'Illustrative convex hull of visible AB2 surfaces.':envelope.reason;
      envelopeStatus.textContent=envelope.ok?'AB3 envelope: '+envelope.members.length+' visible AB2 surfaces; convex hull only, not a policy or neural boundary.':'AB3 envelope unavailable: '+envelope.reason;
      revision.disabled=false;
      proposalButton.disabled=!encodingCompatible || revision.value!=='ab_nao_frame_v1.2' || !full || system.value==='sheet';
      proposalButton.setAttribute('aria-pressed',String(proposalVisible()));
      proposalButton.title=proposalButton.disabled?'Available for the verified v1.2 full-frame graph or PC view.':'Show separately encoded AB0 placement proposals.';
      const encoding=revisionRecords.find(entry=>entry.id===revision.value);
      encodingStatus.textContent=encodingCompatible && encoding
        ? 'Text encoding · '+encoding.id+': '+encoding.measured_original_texts+'/'+encoding.declared_objects+' declared objects measured; '+encoding.changed_original_text_ids.length+' of 36 measured input texts changed and maximum re-encoded vector difference '+Number(encoding.max_vector_l2_delta_vs_rerun_v1_0).toPrecision(2)+' against a fresh v1.0 re-encoding. '+
          (proposalVisible()?'Placement proposal: 39/50 texts measured; three added AB0 text vectors. Its 39-node graph was recomputed in a separate MDS frame. ':'')+
          'Original 24-anchor PCA and alignment are reused; preview records confer no runtime authority.'
        : 'Revision encoding comparison unavailable: the frozen study or revision lineage does not match its recorded inputs.';
      region.disabled=raw;
      neighborhood.disabled=!reg || !overlay.encoder || !measured.has(object.value) || !enabled[displayLevel(object.value)];
      toggles.forEach((button,i)=>button.textContent=raw?['AB0 points','AB1 points','AB2 points','AB3 envelope'][i]:reg?['AB0 primitives','AB1 skills & paths','AB2 macros & surfaces','AB3 envelope'][i]:layers[i]);
      plannerToggle.hidden = !reg || !full;
      plannerToggle.disabled = !overlay.geometry || !enabled[2];
      plannerToggle.textContent = 'AB2 preview surfaces';
      geometry.disabled=!reg;links.disabled=!reg;encoder.disabled=!reg;residual.disabled=!reg || !overlay.encoder;
      groupToggle.disabled=!reg || !overlay.encoder || !groups;
      unknown.disabled=!full||raw;
      previewLegend.replaceChildren();
      const activePreviews=reg&&full&&overlay.geometry&&overlay.planner&&enabled[2]?Object.keys(data.plannerCompositions||{}).filter(id=>isCorrected(id)&&displayLevel(id)===2&&plannerRegionFor(catalog,data.plannerCompositions,all.positions,id)):[];
      if(activePreviews.length){make('span','Visible corrected AB2 previews:',previewLegend);for(const id of activePreviews){const button=make('button',id,previewLegend);button.type='button';button.onclick=()=>pick(id)}}
      if(reg || raw) {
        const ids=current().ids, paired=ids.filter(id=>measured.has(id)).length;
        const proposalCount=proposalVisible()?proposalById.size:0;
        const textCount=paired+proposalCount;
        const declared=ids.filter(id=>Object.hasOwn(catalog,id)).length+proposalCount;
        const drawable=Object.keys(registryRails).filter(id=>displayLevel(id)===1&&registryRails[id].length).length;
        contextTitle.textContent=raw?textCount+' measured text points · '+(ids.length-textCount)+' objects without a plotted PC point. Revision and inspection remain available.':declared+' objects · '+(ids.length-declared)+' unresolved · '+paired+' frozen graph/text pairs'+(proposalCount?' · '+proposalCount+' additional measured text points':'')+' · '+drawable+' drawable AB1 paths. Undrawable objects remain inspectable; surfaces are schematic.';
      } else contextTitle.textContent='Primitives anchor skill paths. Pairs of paths span macro surfaces. The AB3 convex hull is an illustrative geometric envelope.';
      axisKey.textContent=raw?'PC1, PC2 and PC3 are unaligned text-encoder components. Only measured texts have points; graph paths and alignment residuals are not drawn here.':reg
        ? 'G1, G2 and G3 are graph-layout coordinates. Diamonds mark measured text encodings after alignment. Dashes join measured pairs. Open outlines in the outer layout mark unpaired objects; × marks an unresolved reference.'
        : 'Schematic axes: X catalog-list fraction, Y skill lane, Z macro sheet. Shared primitives use the mean of their occurrence coordinates.';
    }
    function refreshMenu() {
      const selected=object.value;
      const {macros,ids}=current();
      object.replaceChildren();
      const inspectIds=envelopeForScene().ok?[family,...ids]:ids;
      const query=find.value.trim().toLowerCase();
      const sortedIds=[...inspectIds].sort((a,b)=>
        (displayLevel(a) ?? Infinity) - (displayLevel(b) ?? Infinity) || a.localeCompare(b,'en'));
      for (const id of sortedIds) {
        const item=catalog[id], proposed=proposalVisible()?proposalById.get(id):null, text=[id,...(item?.expected_effects||[]),...(proposed?.effects||[])].join(' ').toLowerCase();
        if(query && !text.includes(query))continue;
        const level=displayLevel(id);
        object.add(new Option((level===undefined?'Unknown':'AB'+level)+' · '+id+(proposed?' (placement proposal)':isCorrected(id)?' (correction)':''),id));
      }
      const contains=id=>Array.from(object.options).some(o=>o.value===id);
      if(contains(selected))object.value=selected;
      else if(contains(macros[0]))object.value=macros[0];
      syncControls();inspect();draw();
    }

    function displayedNeighbors() {
      if(!isRegistry() || !overlay.encoder || !overlay.neighbors || !enabled[displayLevel(object.value)])return [];
      const ids=new Set(current().ids);
      return (measured.get(object.value)?.neighbors || []).filter(entry=>
        ids.has(entry.id) && measured.has(entry.id) && enabled[displayLevel(entry.id)]);
    }
    function pick(id) {
      find.value='';
      refreshMenu();
      if(!Array.from(object.options).some(o=>o.value===id))return;
      object.value=id;
      syncControls();inspect();draw();
    }
    const memberDiagram=make('section');
    memberDiagram.setAttribute('aria-label','Selected object decomposition');
    memberDiagram.addEventListener('inspect-object',event=>{
      const id=event.detail;
      if(!current().ids.includes(id) && all?.positions[id]){system.value='registry';region.value='full'}
      pick(id);
    });
    function renderHistory(id) {
      if(!overlay.history)return;
      const panel=make('section',undefined,detail);panel.className='dv-history';panel.tabIndex=0;panel.setAttribute('aria-label','Object revision history');
      const title=make('h3','Object revision history',panel);title.id='object-history-heading';
      const obj=catalog[id],current=selectedRevision();
      make('p','Selected revision: '+current.id+' · '+current.status+'.',panel);
      if(id===family){make('p','This geometric envelope is not a declared frame object. No registry history or paired measurement exists for it.',panel);return}
      if(!obj){make('p','This is an unresolved reference; its native level and revision history are unknown.',panel);return}
      if(!frameHistory.verified)make('small',frameHistory.message,panel);
      else make('small','The study hash and revision chain are checked. Registry and patch bytes are not independently verified by this viewer.',panel);
      const list=make('ol',undefined,panel),currentIndex=frameHistory.revisions.indexOf(current);
      frameHistory.revisions.forEach((entry,index)=>{
        const item=make('li',undefined,list),delta=entry.changes.filter(change=>change.object_id===id),level=entry.levels[id];
        make('span',entry.id+' · '+entry.status+' · '+(Number.isInteger(level)?'AB'+level:'level unknown')+(index===currentIndex?' · selected':index>currentIndex?' · later than selection':'')+'. ',item);
        if(delta.length)for(const change of delta){
          make('span','AB'+change.from_level+' → AB'+change.to_level+'. '+change.reason+' ',item);
          const link=make('a',change.patch,item);link.href=change.patch;
        } else make('span',index===0?'Pinned declaration.':'No level change recorded for this object.',item);
        if(entry.registry_sha256){const provenance=make('small',' Registry '+entry.registry_sha256.slice(0,12)+'… · date not supplied.',item);provenance.title='Registry SHA-256: '+entry.registry_sha256;provenance.setAttribute('aria-label',provenance.title+'. Revision date not supplied.')}
      });
      const children=(obj.decomposes_to||[]).map(edge=>edge.object_id);
      make('p','Direct composition from pinned v1.0: '+(children.join(', ')||'none declared')+'.',panel);
      make('p','Declared effects from pinned v1.0: '+((obj.expected_effects||[]).join('; ')||'unspecified')+'.',panel);
      make('p','Declared observable success from pinned v1.0: '+((obj.observable_success||[]).join('; ')||'unspecified')+'. These are declarations, not observed owner evidence.',panel);
      make('p','Inherited source config: frame '+(obj.frame_id||'unspecified')+'; kind '+(obj.kind||'unspecified')+'; owner '+(obj.owner_package||'unspecified')+'; runtime callable '+String(obj.runtime_callable)+'.',panel);
      make('small','Only the level changes recorded above are applied in this preview. Direct composition, effect declarations and source configuration are inherited from the frozen catalog; preview patch contents and runtime effects are not revalidated here.',panel);
      const sample=measured.get(id);
      if(sample?.text)make('p','Frozen encoder input: '+sample.text,panel);
      const knownStudy=frameHistory.study_sha256==='30247904305d2d2b6e5df12a1f82de410f55410fdf4f5923ae00f054e84b6f6d';
      make('p','Frozen v1.0 text study'+(knownStudy?', recorded 2026-12-04 UTC':'; date not verified from this history record')+'. Stored graph layout and alignment are inherited for every revision. '+(encodingCompatible?'The text encoder was rerun on the pinned and preview records; the 36 input texts and vectors match the fresh v1.0 rerun. The original 384-D vectors were not retained in the embedded study.':'Revision re-encoding is unavailable for this history.'),panel);
      const calibration=data.nodes.filter(node=>node.anchor).length,holdout=data.nodes.length-calibration;
      make('small',(knownStudy?'Frozen config: quantized Xenova/all-MiniLM-L6-v2 at revision 751bff37182d3f1213fa05d7196b954e230abad9; masked mean pooling and L2 normalization; graph MDS and fitted similarity alignment. ':'Study configuration is not established by this history record. ')+'Calibration '+calibration+'; held out '+holdout+'.',panel);
      if(!sample || !Array.isArray(sample.graph) || !Array.isArray(sample.aligned)){
        make('p','No paired graph/encoder measurement is available for this object.',panel);return;
      }
      const delta=sample.graph.map((v,i)=>v-sample.aligned[i]);
      if(!delta.every(Number.isFinite)){make('p','Signed residual is unavailable.',panel);return}
      const signed=delta.map(v=>(v>=0?'+':'')+v.toFixed(3)).join(', '),distance=Math.hypot(...delta);
      const relative=Number.isFinite(data.centroid)&&data.centroid>0?(distance/data.centroid).toFixed(3)+'×':'unavailable';
      make('p','Frozen '+(sample.anchor?'calibration':'held-out')+' pair · signed residual (graph minus aligned encoder; G1, G2, G3): ('+signed+') graph units.',panel);
      make('p','Residual magnitude '+distance.toFixed(3)+' graph units / held-out centroid RMS '+(Number.isFinite(data.centroid)?data.centroid.toFixed(3):'unavailable')+' = '+relative+'. Values use rounded stored coordinates.',panel);
      if(frameHistory.study_sha256)make('small','Frozen study SHA-256: '+frameHistory.study_sha256+'.',panel).style.overflowWrap='anywhere';
    }
    function inspect() {
      const id=object.value;
      detail.replaceChildren();
      if(id===family) {
        make('h3','Illustrative AB3 envelope',detail);
        for(const id of zoneIds){const child=make('button','↳ '+id+' · AB2',detail);child.type='button';child.onclick=()=>pick(id);}
        make('p','Convex hull of the currently displayed eligible AB2 surfaces. It encloses their geometry, including any visible corrected previews.',detail);
        make('p','This geometric construction does not establish an active policy, a neural boundary, or a declared AB3 object.',detail);
        renderHistory(id);return;
      }
      const proposed=proposalVisible()?proposalById.get(id):null;
      if(proposed) {
        make('h3',id+' · proposed AB0',detail);
        make('p',proposed.effects.join(' · '),detail);
        make('p','Placement child proposal, not an owner registry release; runtime callable: false. Its measured text vector uses the frozen MiniLM model and tokenizer.',detail);
        make('p','Encoded text: '+proposed.text,detail);
        make('p','Frozen-frame PC: ('+proposed.pc.join(', ')+'); aligned text projection: ('+proposed.aligned.join(', ')+'). The original 24-anchor PCA and alignment were reused without refitting.',detail);
        make('p','No paired graph position or residual exists in the frozen graph frame. The separately recomputed 39-node proposal graph gives ('+proposed.proposal_graph_coordinate.join(', ')+') in its own MDS frame; those coordinates cannot be directly compared with the frozen graph or text projection.',detail);
        make('p','Text and graph coordinates are not evidence of execution, an effect, or a neural policy.',detail);
        make('p','Nearest original catalog texts (384-D cosine): '+proposed.neighbors.map(row=>row.id+' '+row.cosine.toFixed(3)).join('; ')+'.',detail);
        const child=make('button','Inspect place_object',detail);child.type='button';child.onclick=()=>pick('place_object');
        const link=make('a',' Proposed owner patch',detail);link.href='place-object-children.patch';
        return;
      }
      const obj=catalog[id];
      if(!obj) {
        if(id) make('p','Unresolved reference · native level unknown. The catalog lists this ID as a child without a declaration. Its display position has no paired text encoding.',detail);
        else make('p','No matching object in this region.',detail);
        if(id)renderHistory(id);return;
      }
      const description=make('p',(isCorrected(id)?'NAO correction preview · AB':'Native NAO AB')+displayLevel(id)+' · '+obj.kind,detail);
      if(isPc() && !measured.has(id))make('p','No measured encoder PC point for this object; its declaration remains inspectable.',detail);
      description.style.color=colors[displayLevel(id)];
      if(isCorrected(id)){
        make('small','This revision is a local level-change preview. Composition and source configuration below are inherited from the pinned catalog.',detail);
      }
      const alternative = plannerRegionFor(catalog,data.plannerCompositions,all?.positions,id);
      if(alternative){
        const heading=make('h3',isCorrected(id)?'AB2 · four-skill region':'Planner AB2 · proposed composition',detail);
        heading.style.color='#f5a5cf';
        make('p','The planner groups these '+alternative.members.length+' declared AB1 skills: '+alternative.members.join(', ')+'.',detail);
        const other=data.plannerCompositions[id].otherChildren;
        if(other.length)make('p','Additional native dependencies: '+other.join(', ')+'.',detail);
        make('small','The pink surface spans member positions in catalog order. Its interior illustrates membership. Execution order and effects require separate evidence.',detail);
      }
      make('p',(obj.expected_effects||[]).join(' · ')||'Declared effect unspecified.',detail);
      renderHistory(id);
      const facets=make('details',undefined,detail);make('summary','Source facets & shuffled-fit comparison',facets);
      const source=obj.source_details||{};
      for(const [key,label] of [['implementation_status','Implementation status'],['preconditions','Preconditions'],['required_params','Required parameters'],['failure_modes','Failure modes'],['safety_flags','Safety flags'],['planner_guidance','Planner guidance']]){
        const value=source[key];make('p',label+': '+(Array.isArray(value)?value.join('; ')||'none specified':value||'not specified')+'.',facets);
      }
      make('p','Declared observable success: '+((obj.observable_success||[]).join('; ')||'unspecified')+'.',facets);
      make('p','Source: '+(obj.kind||'unspecified')+' · '+(obj.category||'unspecified')+' · owner '+(obj.owner_package||'unspecified')+' · runtime callable '+String(obj.runtime_callable)+' · registry '+(obj.registry_version||'unspecified')+'.',facets);
      const sample=measured.get(id);
      make('p',Number.isFinite(sample?.shamMedian)?'Frozen v1.0 per-object shuffled-fit median: '+sample.shamMedian.toFixed(3)+' graph-layout units. This is a comparison distribution, not observed effect evidence.':'No per-object shuffled-fit median is available.',facets);
      make('h3','Object diagram',detail);
      if(id==='place_object' && proposalVisible())make('small','The three added AB0 children are proposal records; pinned v1.0 declarations remain unchanged.',detail);
      detail.append(memberDiagram);
      const revisionCatalog=Object.fromEntries(Object.entries(catalog).map(([key,value])=>[key,{...value,ab_level:displayLevel(key)}]));
      if(proposalVisible())for(const proposal of proposalById.values())revisionCatalog[proposal.id]={
        ab_level:0,kind:'primitive',decomposes_to:[],parent_object_ids:['place_object']
      };
      window.renderObjectDiagram(memberDiagram,{id},revisionCatalog,'Composition');
      if(isRegistry()) {
        const observed=measured.get(id);
        make('p',observed ? 'Aligned text pair · '+(observed.anchor?'calibration':'held out')+' · residual '+observed.error.toFixed(2)+' graph units.' : 'Unpaired declaration · supplemental display placement.',detail);
        if(observed)make('small',atlasResidualOffset(observed,data.centroid),detail);
        const children=[...new Set((obj.decomposes_to||[]).map(edge=>edge.object_id))];
        const declared=children.filter(child=>Object.hasOwn(catalog,child)).length;
        const paired=children.filter(child=>measured.has(child)).length;
        make('p','Pinned direct children: '+declared+'/'+children.length+' declared; '+paired+'/'+children.length+' have measured text vectors. Missing declarations are not measured geometry.',detail);
        if(id==='place_object' && proposalVisible())make('p','With the separate placement proposal: 4/4 direct children declared and 4/4 text vectors measured. The three new records remain non-callable proposals; none has a graph pair or residual.',detail);
      }
      if(!isRegistry() && obj.ab_level===0 && !Object.hasOwn(points,id)) make('p','This direct primitive has no position on the displayed skill paths.',detail);
      if(obj.parent_object_ids?.length) make('p','Declared parents: '+obj.parent_object_ids.join(', ')+'.',detail);
      if(displayLevel(id)===1) {
        const drawn=(isRegistry()?registryRails:sheetRails)[id]?.length;
        const pathNote=drawn?'The illustrated path connects positioned AB0 children in catalog order.':
          obj.decomposes_to.length?'This skill has declared children without a complete drawable AB0-only path in this view. Inspect their levels and declaration status below.':'This skill has no declared children and no drawable AB0 path.';
        make('p',pathNote,detail);
      }
      if(obj.ab_level===2 && zones[id]) {
        make('p','The ribbon interpolates between its two positioned skill paths at equal fractions of their lengths.',detail);
        const direct=directPrimitives[id] || [];
        if(direct.length) make('p','Additional direct AB0 edges from this macro to: '+direct.join(', ')+'. A direct child may also appear on a skill path.',detail);
      }
      if(isRegistry() && overlay.encoder && overlay.neighbors) {
        make('h3','Encoder neighbors',detail);
        const entries=displayedNeighbors();
        if(entries.length){
          make('small','Top three in the measured 384-D text vectors, filtered to visible objects. Lines connect aligned diamonds.',detail);
          const list=make('ul',undefined,detail);list.className='dv-neighbors';
          for(const entry of entries){
            const row=make('li',undefined,list);
            const button=make('button',entry.id+' · cosine '+Number(entry.cosine).toFixed(3)+' · '+entry.hops+' graph hops',row);
            button.type='button';button.onclick=()=>pick(entry.id);
          }
        } else make('small',measured.has(id)?'No eligible neighbors in the visible subset.':'No paired encoder sample for this object.',detail);
      }
      if(isRegistry() && overlay.encoder && overlay.groups && groups){
        make('h3','Reciprocal encoder group',detail);
        const index=groupOf.get(id),scope=new Set(current().ids);
        if(index===undefined || !enabled[displayLevel(id)])make('small','No visible group for this object.',detail);
        else {
          const visible=groups.groups[index].filter(key=>scope.has(key)&&enabled[displayLevel(key)]);
          make('p','Group '+(index+1)+' · '+visible.length+' visible of '+groups.groups[index].length+' members.',detail).style.color=groupInk(index);
          make('small','Connected by reciprocal top-'+groups.neighborCount+' text similarity links at cosine ≥ '+groups.minCosine+'. Membership is descriptive.',detail);
          const list=make('ul',undefined,detail);list.className='dv-neighbors';
          for(const member of visible){
            const row=make('li',undefined,list);
            const btn=make('button',member,row);btn.type='button';btn.onclick=()=>pick(member);
          }
        }
      }
    }
    object.onchange=()=>{syncControls();inspect();draw()};
    region.onchange=()=>{
      if(region.value==='full')system.value='registry';
      find.value='';refreshMenu();
    };
    system.onchange=()=>{
      region.value=system.value==='sheet'?'all':'full';
      find.value='';refreshMenu();
    };
    projection.onchange=()=>{halt();targetYaw=yaw;targetPitch=pitch;targetZoom=zoom;targetPanX=panX;targetPanY=panY;draw()};
    find.oninput=refreshMenu;

    let lastFocusKey = '';
    function draw() {
      svg.replaceChildren();
      const {full,macros,skills,atoms,ids}=current();
      const reg=isRegistry(),raw=isPc(),coordsById=raw?Object.fromEntries(data.nodes.map(node=>[node.id,node.pc])):reg?all.positions:points;
      const paths=reg?all.paths:curves,rails=reg?registryRails:sheetRails;
      const surfaces=id=>zones[id].map(key=>rails[key]);
      const hasSurface=id=>surfaces(id).length===2 && surfaces(id).every(rail=>rail?.length);
      const positioned=(reg||raw?ids:atoms).filter(id=>Object.hasOwn(coordsById,id) && !(proposalVisible() && proposalById.has(id)));
      if(!positioned.length) return;
      const sceneCoords=positioned.map(id=>coordsById[id]);
      if(reg && overlay.encoder) for(const id of ids) if(measured.has(id))sceneCoords.push(measured.get(id).aligned);
      if(proposalVisible() && enabled[0] && (raw || overlay.encoder))for(const item of proposalById.values())sceneCoords.push(raw?item.pc:item.aligned);
      let coords=sceneCoords;
      const focusKey=overlay.focus ? [system.value,region.value,object.value].join('/') : '';
      if(focusKey!==lastFocusKey) { panX=panY=targetPanX=targetPanY=0; lastFocusKey=focusKey; }
      if(overlay.focus && object.value) {
        const key=object.value, local=new Set([key]);
        const addMembers=id=>{
          for(const edge of catalog[id]?.decomposes_to||[]) local.add(edge.object_id);
          for(const child of paths[id]||[]) local.add(child);
        };
        if(key===family) {
          for(const macro of macros) for(const skill of zones[macro]) addMembers(skill);
        } else {
          addMembers(key);
          for(const skill of zones[key]||[]) addMembers(skill);
          if(catalog[key]?.ab_level===0)
            for(const parent of catalog[key].parent_object_ids) local.add(parent);
        }
        const support=[...local].filter(id=>positioned.includes(id)).map(id=>coordsById[id]);
        if(reg && overlay.encoder && measured.has(key)) support.push(measured.get(key).aligned);
        if(proposalVisible() && proposalById.has(key) && (raw || overlay.encoder))support.push(raw?proposalById.get(key).pc:proposalById.get(key).aligned);
        if(support.length) coords=support;
      }
      const mins=[0,1,2].map(k=>Math.min(...coords.map(p=>p[k])));
      const maxes=[0,1,2].map(k=>Math.max(...coords.map(p=>p[k])));
      const center=mins.map((v,k)=>(v+maxes[k])/2);
      const ca=Math.cos(yaw),sa=Math.sin(yaw),cb=Math.cos(pitch),sb=Math.sin(pitch);
      function rotatePoint(p, azimuth=ca, azimuthSin=sa, elevation=cb, elevationSin=sb) {
        const [x,y,z]=p.map((v,i)=>v-center[i]);
        if(projection.value==='3d') {
          const horizontal=azimuthSin*x+azimuth*z;
          return [azimuth*x-azimuthSin*z,elevation*y-elevationSin*horizontal,elevationSin*y+elevation*horizontal];
        }
        if(projection.value==='xz')return [x,z,y];
        if(projection.value==='yz')return [y,z,x];
        return [x,y,z];
      }
      // Fit to the home camera once per scene. Dragging never changes camera scale.
      const home=[Math.cos(-.54),Math.sin(-.54),Math.cos(.4),Math.sin(.4)];
      const reference=coords.map(p=>rotatePoint(p,...home));
      const extents=[0,1].map(k=>Math.max(overlay.focus?.65:.05,...reference.map(p=>Math.abs(p[k]))));
      const scale=zoom*Math.min(263/extents[0],166/extents[1]);
      function project(p) {
        const [u,v,d]=rotatePoint(p);
        return [320+panX+scale*u,211+panY-scale*v,d];
      }
      function segment(start,end,color,width,extra={}) {
        const [x1,y1]=project(start),[x2,y2]=project(end);
        return vector('line',{x1,y1,x2,y2,stroke:color,'stroke-width':width,...extra},svg);
      }
      if(overlay.axes) {
        const axes=raw?['PC1','PC2','PC3']:reg?['G1','G2','G3']:['X','Y','Z'];
        for(let k=0;k<3;k++) {
          if(projection.value!=='3d' && !projection.value.includes('xyz'[k]))continue;
          const end=mins.slice();end[k]=maxes[k];segment(mins,end,'#546b71',1);
          for(const step of [0,.5,1]) {
            if(step===0 && k!==0)continue;
            const tick=mins.slice();tick[k]+=(maxes[k]-mins[k])*step;
            const [x,y]=project(tick);
            vector('line',{x1:x,y1:y-2,x2:x,y2:y+2,stroke:'#a4b6bd'},svg);
            const caption=vector('text',{x:x+3,y:y+13,fill:'#b1c3c7','font-size':10,'pointer-events':'none'},svg);
            caption.textContent=(step===1?axes[k]+' ':'')+Number(tick[k].toFixed(1));
          }
        }
      }
      const visible=id=>{const level=displayLevel(id);return level===undefined?overlay.unknown:enabled[level]};
      if(reg && overlay.edges) {
        const defs=vector('defs',{},svg);
        const marker=vector('marker',{id:'dv-edge-arrow',viewBox:'0 0 8 8',refX:7,refY:4,orient:'auto',markerWidth:4,markerHeight:4},defs);
        vector('path',{d:'M0 0L8 4L0 8Z',fill:'context-stroke'},marker);
        const inScene=new Set(positioned);
        for(const [parent,child] of registryEdges) if(inScene.has(parent)&&inScene.has(child)&&visible(parent)&&visible(child)) {
          const focused=object.value===parent||object.value===child;
          segment(coordsById[parent],coordsById[child],colors[displayLevel(parent)],focused?2:1,{'stroke-opacity':focused?.9:.28,'data-a':parent,'data-b':child,'data-mark':'registry-edge','marker-end':'url(#dv-edge-arrow)'});
        }
      }
      const polygons=[];
      function face(corners,color,id,alpha,kind='surface') {
        const vertices=corners.map(project);
        polygons.push({vertices,color,id,alpha,kind,depth:vertices.reduce((total,p)=>total+p[2],0)/vertices.length});
      }
      function strip(left,right,id,color,alpha) {
        for(let i=1;i<left.length;i++) face([left[i-1],left[i],right[i],right[i-1]],color,id,alpha);
      }
      const envelope=envelopeForScene();
      const volume=envelope.ok && (reg?registryEnvelope:enabled[3]);
      if(volume) {
        for(const triangle of envelope.faces)
          face(triangle.map(i=>envelope.vertices[i]),colors[3],family,.13,'envelope');
        const metadata=vector('metadata',{'data-mark':'envelope-proof'},svg);
        metadata.textContent=JSON.stringify({members:envelope.members,vertices:envelope.vertices,faces:envelope.faces});
      }
      if(!raw && enabled[2] && (!reg || overlay.geometry)) for(const id of macros.filter(id=>hasSurface(id) && displayLevel(id)===2)) {
        const [a,b]=surfaces(id);
        strip(a,b,id,colors[2],object.value===id?.53:.32);
      }
      // Corrected previews are independent of selection. The pinned revision may
      // still show one selected alternative as a proposed planner grouping.
      const plannerPatches=[];
      if(reg && full && overlay.geometry && overlay.planner && enabled[2]) {
        for(const id of Object.keys(data.plannerCompositions||{})) {
          if(!isCorrected(id) || displayLevel(id)!==2)continue;
          const patch=plannerRegionFor(catalog,data.plannerCompositions,coordsById,id);
          if(patch)plannerPatches.push({id,patch,corrected:true});
        }
      }
      if(reg && full && overlay.geometry && overlay.planner && !isCorrected(object.value) && enabled[displayLevel(object.value)]) {
        const patch=plannerRegionFor(catalog,data.plannerCompositions,coordsById,object.value);
        if(patch)plannerPatches.push({id:object.value,patch,corrected:false});
      }
      for(const {id,patch,corrected} of plannerPatches) {
        const {vertices,center}=patch;
        for(let i=0;i<vertices.length;i++)
          face([center,vertices[i],vertices[(i+1)%vertices.length]],'#f5a5cf',id,id===object.value?.52:.32,corrected?'corrected-surface':'proposed-surface');
      }
      const plannerPatch=plannerPatches.find(entry=>entry.id===object.value)?.patch;
      for(const face of polygons.sort((a,b)=>a.depth-b.depth)) {
        vector('polygon',{points:face.vertices.map(p=>p.slice(0,2).join(',')).join(' '),
          fill:face.color,'fill-opacity':face.alpha,stroke:face.color,'stroke-opacity':face.alpha/2,
          'stroke-width':.7,'data-object':face.id,'data-mark':face.kind},svg);
      }
      const labelPositions=[];
      const captions=vector('g',{'pointer-events':'none'},svg);
      function labelAt(text,p,color) {
        const width=6.8*text.length+9;
        const x=Math.max(4,Math.min(635-width,p[0]+7));
        let y=Math.max(14,Math.min(426,p[1]-7));
        for(let i=0;i<12 && labelPositions.some(q=>x<q.x+q.width && x+width>q.x && Math.abs(y-q.y)<15);i++) y=y>410?14:y+17;
        labelPositions.push({x,y,width});
        const textNode=vector('text',{x,y,fill:color,'font-size':12,'paint-order':'stroke',stroke:'#101c20','stroke-width':3,'pointer-events':'none','data-label':text},captions);
        textNode.textContent=text;
      }
      if(!raw && enabled[1] && (!reg || overlay.geometry)) for(const id of skills) {
        if(!rails[id]?.length) continue;
        const vertices=paths[id].map(key=>project(coordsById[key]));
        vector('polyline',{points:vertices.map(p=>p.slice(0,2).join(',')).join(' '),fill:'none',stroke:colors[1],
          'stroke-width':object.value===id?4:2.4,'stroke-linejoin':'round','data-object':id},svg);
        if(!full || id===object.value)labelAt(id,project(rails[id][9]),colors[1]);
      }
      for(const id of positioned) {
        const level=reg||raw?displayLevel(id):0;
        if(!visible(id))continue;
        const [x,y]=project(coordsById[id]);
        const active=id===object.value;
        const color=colors[level] || '#e3e7ec';
        const outline=reg && supplemental.has(id);
        const attrs={fill:outline?'#111b20':color,stroke:active?'#fff':outline?color:'#101c20','stroke-width':active?2:1.5,'data-object':id,'data-mark':raw?'encoder-pc':'source'};
        const r=active?6:4;
        if((reg||raw) && level===undefined) vector('path',{d:`M${x-r},${y-r}l${2*r},${2*r}m0,${-2*r}l${-2*r},${2*r}`,...attrs,stroke:color,fill:'none'},svg);
        else if((reg||raw) && level===1)vector('rect',{x:x-r,y:y-r,width:2*r,height:2*r,...attrs},svg);
        else if((reg||raw) && level===2)vector('polygon',{points:[[x-r,y],[x-r/2,y-r],[x+r/2,y-r],[x+r,y],[x+r/2,y+r],[x-r/2,y+r]].map(p=>p.join(',')).join(' '),...attrs},svg);
        else vector('circle',{cx:x,cy:y,r,...attrs},svg);
        if(active)labelAt(id,[x,y],color);
      }
      if(proposalVisible() && enabled[0] && (raw || overlay.encoder))for(const item of proposalById.values()) {
        const [x,y]=project(raw?item.pc:item.aligned),r=item.id===object.value?6:4;
        vector('polygon',{points:`${x},${y-r} ${x+r},${y} ${x},${y+r} ${x-r},${y}`,
          fill:'#ffe19c',stroke:'#7e5c25','stroke-width':1.5,'data-object':item.id,'data-mark':'proposal-text'},svg);
        if(item.id===object.value)labelAt(item.id+' · proposed text',[x,y],'#ffe19c');
      }
      const showGroups=reg && overlay.encoder && overlay.groups && groups;
      if(showGroups) {
        const local=new Set(positioned);
        for(const [a,b] of groups.links) {
          if(!local.has(a)||!local.has(b)||!visible(a)||!visible(b)||!measured.has(a)||!measured.has(b))continue;
          segment(measured.get(a).aligned,measured.get(b).aligned,groupInk(groupOf.get(a)),2,
            {'stroke-opacity':.85,'data-a':a,'data-b':b,'data-mark':'encoder-group','pointer-events':'none'});
        }
      }
      const neighborEntries=displayedNeighbors(), seed=measured.get(object.value);
      if(seed)for(const neighbor of neighborEntries){
        segment(seed.aligned,measured.get(neighbor.id).aligned,'#f5e66c',2,
          {'stroke-opacity':.9,'data-mark':'encoder-neighbor','pointer-events':'none'});
      }
      const neighborIds=new Set(neighborEntries.map(row=>row.id));
      if(reg && overlay.encoder) for(const id of positioned) {
        const sample=measured.get(id);
        if(!sample || !visible(id))continue;
        const [x,y]=project(sample.aligned),r=3.5;
        if(overlay.residual)segment(coordsById[id],sample.aligned,'#ffb98f',id===object.value?2.3:1,
          {'stroke-dasharray':'3 3','stroke-opacity':id===object.value?.95:.55,'data-mark':'residual','data-object':id});
        vector('polygon',{points:`${x},${y-r} ${x+r},${y} ${x},${y+r} ${x-r},${y}`,fill:showGroups && groupOf.has(id)?groupInk(groupOf.get(id)):'#ffbb8f',stroke:neighborEntries.length && (neighborIds.has(id)||id===object.value)?'#f5e66c':'none',
          'stroke-width':id===object.value?3:2,'data-object':id,'data-mark':'encoder'},svg);
      }
      if(!raw && enabled[2] && (!reg || overlay.geometry)) for(const id of macros.filter(id=>hasSurface(id) && displayLevel(id)===2)) {
        const [a,b]=surfaces(id);
        labelAt(id,project(a[9].map((v,i)=>(v+b[9][i])/2)),colors[2]);
      }
      if(volume) {
        const centroid=[0,1,2].map(i=>envelope.vertices.reduce((sum,p)=>sum+p[i],0)/envelope.vertices.length);
        labelAt('AB3 convex hull',project(centroid),colors[3]);
      }
      // Paint selection last, after translucent geometry and encoder connections.
      const selected=object.value,selection=catalog[selected],level=displayLevel(selected);
      const related=new Set([selected,...(selection?.parent_object_ids||[]),
        ...(selection?.decomposes_to||[]).map(edge=>edge.object_id),...neighborEntries.map(e=>e.id)]);
      if(level===2)for(const skill of zones[selected]||[])for(const atom of paths[skill]||[])related.add(atom);
      if(selected===family)for(const id of envelope.members||[])related.add(id);
      if(selected)for(const mark of svg.querySelectorAll('[data-object],[data-a],[data-label]')){
        const {object:id,a,b,label}=mark.dataset;
        if(!overlay.focus && (id===family || label==='AB3 convex hull' || mark.dataset.mark==='corrected-surface' || mark.dataset.mark==='surface'))continue;
        if(related.has(id)||related.has(label)||(related.has(a)&&related.has(b)))continue;
        const line=['line','polyline','polygon'].includes(mark.tagName) && mark.dataset.mark!=='source' && mark.dataset.mark!=='encoder';
        if(overlay.focus && (line||label))mark.setAttribute('display','none');
        else mark.setAttribute('opacity',overlay.focus?'.16':mark.dataset.mark==='registry-edge'?'.28':line?'.72':'.72');
      }
      const foreground=vector('g',{'data-mark':'selection','pointer-events':'none'},svg);
      function highlight(vertices) {
        if(vertices.length<2)return;
        const xy=vertices.map(p=>project(p).slice(0,2).join(',')).join(' ');
        for(const [stroke,width] of [['#0c181b',7],['#fff1a9',3.2]])
          vector('polyline',{points:xy,fill:'none',stroke,'stroke-width':width,
            'stroke-linejoin':'round','stroke-linecap':'round'},foreground);
      }
      function ring(p){
        const [cx,cy]=project(p);
        vector('circle',{cx,cy,r:8,fill:'none',stroke:'#0a1518','stroke-width':5},foreground);
        vector('circle',{cx,cy,r:8,fill:'none',stroke:'#fff1a9','stroke-width':2.5},foreground);
      }
      if(proposalVisible() && proposalById.has(selected) && enabled[0] && (raw || overlay.encoder))ring(raw?proposalById.get(selected).pc:proposalById.get(selected).aligned);
      else if(level!==undefined && enabled[level] && coordsById[selected] && !(proposalVisible() && proposalById.has(selected)))ring(coordsById[selected]);
      const geometryVisible=!raw && (!reg || overlay.geometry);
      if(level===1 && enabled[1] && geometryVisible && rails[selected]?.length) {
        const ids=paths[selected];highlight(ids.map(key=>coordsById[key]));
        for(const key of [ids[0],ids[ids.length-1]])labelAt(key,project(coordsById[key]),'#e4ffd9');
      }
      if(level===2 && enabled[2] && geometryVisible && macros.includes(selected) && hasSurface(selected)){
        const [a,b]=surfaces(selected);highlight([...a,...b.slice().reverse(),a[0]]);
        for(const skill of zones[selected])labelAt(skill,project(rails[skill][6]),'#e4ffd9');
      }
      if(plannerPatch){
        const xy=plannerPatch.vertices.map(p=>project(p).slice(0,2).join(',')).join(' ');
        vector('polygon',{points:xy,fill:'none',stroke:'#ffb2dc','stroke-width':3,
          'stroke-dasharray':'6 3','data-mark':'planner-region'},foreground);
        for(const member of plannerPatch.members)labelAt(member,project(coordsById[member]),'#ffd4ec');
        labelAt((isCorrected(selected)?'Corrected AB2 · ':'Planner AB2 · ')+selected,project(plannerPatch.center),'#ffb2dc');
      }
      if(selected===family && volume){
        const seen=new Set();
        for(const triangle of envelope.faces)for(let i=0;i<3;i++) {
          const a=triangle[i],b=triangle[(i+1)%3],key=[a,b].sort((x,y)=>x-y).join('/');
          if(!seen.has(key)){seen.add(key);highlight([envelope.vertices[a],envelope.vertices[b]])}
        }
      }
      const selectedCaption=Array.from(captions.children).find(node=>node.textContent===selected);
      if(selectedCaption){selectedCaption.setAttribute('fill','#fff5b3');selectedCaption.setAttribute('font-weight','bold');captions.append(selectedCaption)}
      svg.append(captions);
      if(overlay.axes) {
        const axes=raw?['PC1','PC2','PC3']:reg?['G1','G2','G3']:['X','Y','Z'];
        const group=vector('g',{'data-mark':'axis-triad','pointer-events':'none','aria-label':'Axis orientation'},svg);
        vector('rect',{x:549,y:349,width:82,height:82,rx:8,fill:'#101c20','fill-opacity':.82},group);
        const origin=[590,390],inks=['#75cfff','#9fe4a0','#ffbd83'];
        for(let k=0;k<3;k++) {
          const tip=center.slice();tip[k]+=1;
          const [u,v]=rotatePoint(tip),x=origin[0]+u*25,y=origin[1]-v*25;
          vector('line',{x1:origin[0],y1:origin[1],x2:x,y2:y,stroke:inks[k],'stroke-width':2,'data-axis':axes[k]},group);
          const text=vector('text',{x:x+3,y:y-3,fill:inks[k],'font-size':10},group);text.textContent=axes[k];
        }
        vector('circle',{cx:origin[0],cy:origin[1],r:2,fill:'#e6eeee'},group);
      }

    }

    function animate(time) {
      const dt=lastFrame?Math.min(50,time-lastFrame):16;
      lastFrame=time;
      const t=reduced.matches?1:1-Math.exp(-dt/140);
      yaw+=(targetYaw-yaw)*t;pitch+=(targetPitch-pitch)*t;zoom+=(targetZoom-zoom)*t;panX+=(targetPanX-panX)*t;panY+=(targetPanY-panY)*t;
      if(Math.max(Math.abs(targetYaw-yaw),Math.abs(targetPitch-pitch),Math.abs(targetZoom-zoom),Math.abs(targetPanX-panX),Math.abs(targetPanY-panY))<.0008) {
        yaw=targetYaw;pitch=targetPitch;zoom=targetZoom;panX=targetPanX;panY=targetPanY;halt();draw();return;
      }
      draw();frame=requestAnimationFrame(animate);
    }
    function rotate(dx,dy) {
      if(projection.value!=='3d')return;
      targetYaw+=Math.max(-.18,Math.min(.18,dx));targetPitch=Math.max(-1.47,Math.min(1.47,targetPitch-Math.max(-.18,Math.min(.18,dy))));
      while(targetYaw>Math.PI){targetYaw-=2*Math.PI;yaw-=2*Math.PI}while(targetYaw< -Math.PI){targetYaw+=2*Math.PI;yaw+=2*Math.PI}
      scheduleCamera();
    }
    svg.addEventListener('wheel',event=>{
      if(!event.deltaY)return;
      const matrix=svg.getScreenCTM();
      const pointer=matrix?new DOMPoint(event.clientX,event.clientY).matrixTransform(matrix.inverse()):null;
      const unit=event.deltaMode===1?16:event.deltaMode===2?svg.clientHeight:1;
      const delta=Math.max(-160,Math.min(160,event.deltaY*unit));
      event.preventDefault();magnify(Math.exp(-delta*.001),pointer);
    },{passive:false});
    svg.onpointerdown=e=>{
      drag=[e.clientX,e.clientY]; moved=false;
      svg.setPointerCapture(e.pointerId);
    };
    svg.onpointermove=e=>{
      if(!drag) return;
      const dx=e.clientX-drag[0],dy=e.clientY-drag[1];
      if(Math.abs(dx)+Math.abs(dy)<2) return;
      moved=true; drag=[e.clientX,e.clientY]; rotate(dx*.0035,dy*.0035);
    };
    svg.onpointerup=e=>{
      if(drag && !moved) {
        const id=document.elementFromPoint(e.clientX,e.clientY)?.getAttribute('data-object');
        if(id)pick(id);
      }
      drag=null;
    };
    svg.onpointercancel=()=>{drag=null};
    svg.onkeydown=e=>{
      const steps={ArrowLeft:[-.13,0],ArrowRight:[.13,0],ArrowUp:[0,-.13],ArrowDown:[0,.13]};
      if(steps[e.key]) { e.preventDefault();rotate(...steps[e.key]); }
      else if(['+','=','-'].includes(e.key)){e.preventDefault();magnify(e.key==='-'?.8:1.25)}
    };
    refreshMenu();
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',initialize,{once:true});
  else initialize();
})();
