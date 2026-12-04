// Read-only diagrams for the standalone inspector. Only source-backed flows have transitions.
(() => {
  const pin = '81b14ef1fa5fc795f46aad90f022e8fbd38e2472';
  const sourceRoot = 'https://github.com/ieverythng/nao-ros4hri-bridge/blob/' + pin;
  const fakeServer = sourceRoot + '/src/fake_skills/fake_skills/action_server.py';
  const fixedSkills = new Set([
    'navigate_to', 'find_object', 'perform_motion', 'wave_greet', 'inspect_area',
    'look_at', 'walk_to', 'pick_object', 'place_object', 'bring_object',
  ]);
  const ns = 'http://www.w3.org/2000/svg';
  const memory = new WeakMap();

  function element(tag, text) {
    const el = document.createElement(tag);
    if (text !== undefined) el.textContent = text;
    return el;
  }

  function vector(tag, attrs, text) {
    const el = document.createElementNS(ns, tag);
    for (const [key, value] of Object.entries(attrs)) el.setAttribute(key, value);
    if (text !== undefined) el.textContent = text;
    return el;
  }

  function sourceLink(title, href) {
    const link = element('a', title);
    link.href = href;
    link.target = '_blank';
    link.rel = 'noopener';
    return link;
  }

  let flowCount=0;
  function lifecycle(container) {
    const arrowId='inspector-flow-arrow-'+(++flowCount);
    const svg = vector('svg', {viewBox:'0 0 278 292', role:'img', width:'100%',
      'aria-label':'Fake action lifecycle. Preparing aborts if the knowledge-base guard rejects. Otherwise the engine runs. Cancellation requested after the engine returns leads to canceled. On the normal completion path, a succeeded payload leads to succeeded and any other status to aborted.'});
    const defs = vector('defs', {});
    const marker = vector('marker', {id:arrowId, viewBox:'0 0 10 10',
      refX:9, refY:5, markerWidth:5, markerHeight:5, orient:'auto'});
    marker.append(vector('path', {d:'M0 0 L10 5 L0 10 Z', fill:'#c3d8d6'}));
    defs.append(marker);
    svg.append(defs);
    function edge(path) {
      svg.append(vector('path', {d:path, fill:'none', stroke:'#c3d8d6',
        'stroke-width':1.6, 'marker-end':'url(#'+arrowId+')'}));
    }
    function label(x,y,text) {
      svg.append(vector('text', {x,y, fill:'#c8d7d8','font-size':10.5,
        'text-anchor':'middle', stroke:'#172629', 'stroke-width':4, 'paint-order':'stroke'}, text));
    }
    function state(x,y,w,name,color) {
      svg.append(vector('rect', {x,y,width:w,height:28,rx:5,fill:'#132025',stroke:color}));
      svg.append(vector('text', {x:x+w/2,y:y+18.5,'font-size':12,'text-anchor':'middle',
        fill:color}, name));
    }
    edge('M73 34 V82'); label(106,62,'guard passes');
    edge('M134 20 H160 V62 H179'); label(201,35,'guard rejects');
    edge('M73 110 V158'); label(84,138,'no cancel request');
    edge('M134 96 H159 V131 H179'); label(205,106,'cancel requested');
    edge('M73 186 V211 H54 V252'); label(61,235,'status succeeded');
    edge('M73 211 H210 V252'); label(205,235,'other status');
    state(12,6,122,'Preparing','#c6dded');
    state(180,48,86,'Aborted','#ffbba8');
    state(12,82,122,'Run fake engine','#c6dded');
    state(180,117,86,'Canceled','#f6d58e');
    state(12,158,122,'Completing','#c6dded');
    state(5,252,98,'Succeeded','#94e8c0');
    state(161,252,98,'Aborted','#ffbba8');
    container.append(svg,sourceLink('Fake server · lifecycle ↗',fakeServer+'#L187-L242'));
  }

  function composition(container, node, catalog) {
    const obj=catalog[node.id];
    const graph=element('div');
    graph.style.cssText='margin:.65rem 0;padding:.65rem;border:1px solid #436065;border-radius:6px';
    graph.append(element('strong',node.id));
    if (!obj || !obj.decomposes_to.length) {
      graph.append(element('p',obj?'No declared children.':'Declaration unavailable.'));
    } else {
      const branch=element('div');
      branch.style.cssText='margin:.5rem 0 0 .5rem;border-left:2px solid #78aeb9';
      for (const edge of obj.decomposes_to) {
        const child=catalog[edge.object_id];
        const button=element('button','↳ '+edge.object_id+' · '+(child?'AB'+child.ab_level:'unknown'));
        button.type='button';
        button.style.cssText='display:block;text-align:left;margin:.35rem 0;padding:.35rem .45rem;max-width:100%;overflow-wrap:anywhere';
        button.addEventListener('click',()=>container.dispatchEvent(
          new CustomEvent('inspect-object',{bubbles:true,detail:edge.object_id})));
        branch.append(button);
        if(obj.ab_level>=2 && child?.decomposes_to?.length){
          const primitives=element('details'), summary=element('summary',
            'Members of '+edge.object_id+' ('+child.decomposes_to.length+')');
          primitives.append(summary);
          primitives.style.cssText='margin:0 0 .5rem 1rem';
          for(const member of child.decomposes_to){
            const ref=catalog[member.object_id];
            const link=element('button','↳ '+member.object_id+' · '+(ref?'AB'+ref.ab_level:'unknown'));
            link.type='button';link.style.cssText=button.style.cssText;
            link.onclick=()=>container.dispatchEvent(new CustomEvent('inspect-object',
              {bubbles:true,detail:member.object_id}));
            primitives.append(link);
          }
          branch.append(primitives);
        }
      }
      graph.append(branch);
    }
    container.append(graph,element('small','Arrows indicate declared membership. Sibling order is unspecified.'));
    if(obj?.ab_level>=2 && obj.source_details?.planner_guidance?.length){
      container.append(element('p','Catalog guidance: '+obj.source_details.planner_guidance.join(' ')));
    }
  }

  function guidance(container) {
    const flow=element('p','look_at  →  wave_greet');
    flow.style.cssText='border:1px solid #69798d;border-radius:6px;padding:.7rem;font-weight:600';
    container.append(flow,element('p','The catalog recommends this expansion until a macro executor is available.'),
      sourceLink('Pinned macro guidance ↗',sourceRoot+'/docs/architecture/ab_registry_input.json'));
  }

  window.renderObjectDiagram = function (container, node, catalog, initialMode) {
    const hasLifecycle=fixedSkills.has(node.id);
    const hasGuidance=node.id==='wave_at';
    const choices=hasLifecycle?['Lifecycle','Composition']:hasGuidance?['Composition','Suggested order']:['Composition'];
    const prior=memory.get(container);
    const mode=prior?.id===node.id && choices.includes(prior.mode)?prior.mode:choices.includes(initialMode)?initialMode:choices[0];
    container.replaceChildren();
    const switches=element('div'),panel=element('div');
    switches.style.cssText='display:flex;flex-wrap:wrap;gap:.35rem;margin:.5rem 0';
    for (const choice of choices) {
      const button=element('button',choice);
      button.type='button';
      button.setAttribute('aria-pressed',String(choice===mode));
      button.onclick=()=>{
        memory.set(container,{id:node.id,mode:choice});
        window.renderObjectDiagram(container,node,catalog,initialMode);
        [...container.querySelectorAll('button')].find(b=>b.textContent===choice)?.focus();
      };
      switches.append(button);
    }
    container.append(switches,panel);
    if (mode==='Lifecycle') {
      panel.append(element('small','Source-defined fake action server · normal returns'));
      lifecycle(panel);
      if (node.id==='find_object') {
        panel.append(element('p','For this fixture, found and success return a succeeded payload. Ambiguous returns a failed payload with two candidate objects.'),
          sourceLink('find_object · result branches ↗',sourceRoot+'/src/fake_skills/fake_skills/skills/find_object.py#L19-L67'));
      }
    } else if (mode==='Suggested order') guidance(panel);
    else composition(panel,node,catalog);
  };
})();
