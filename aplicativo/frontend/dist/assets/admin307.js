/* Shared presentation controls: no data access. */
export function createAdminUI(React){
  const h=React.createElement;
  const paths={review:['M9 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V5a2 2 0 0 0-2-2h-3','M9 3a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2H9z','m8 12 2 2 5-5','M8 17h8'],management:['M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8','M20.9 13.5v-3l-2-.7-.7-1.7.9-1.9-2.2-2.2-1.9.9-1.7-.7-.7-2h-3l-.7 2-1.7.7-1.9-.9-2.2 2.2.9 1.9-.7 1.7-2 .7v3l2 .7.7 1.7-.9 1.9 2.2 2.2 1.9-.9 1.7.7.7 2h3l.7-2 1.7-.7 1.9.9 2.2-2.2-.9-1.9.7-1.7z'],insight:['M3 3v18h18','m6 15 4-4 4 3 6-7','M16 7h4v4']};
  function icon(type){return function Icon({size=20,strokeWidth=1.8}={}){return h('svg',{width:size,height:size,viewBox:'0 0 24 24',fill:'none',stroke:'currentColor',strokeWidth,strokeLinecap:'round',strokeLinejoin:'round','aria-hidden':'true','data-admin-icon':type},...paths[type].map((d,i)=>h('path',{d,key:i})))}}
  const ReviewIcon=icon('review'),ManagementIcon=icon('management'),InsightIcon=icon('insight');
  const icons={review:ReviewIcon,management:ManagementIcon,insight:InsightIcon};
  function PageHeader({kind,title,description,action}){const Icon=icons[kind];return h('header',{className:`a307-header a307-${kind}`},h('div',{className:'a307-header-main'},h('span',{className:'a307-icon'},h(Icon,{size:27})),h('div',null,h('p',{className:'a307-eyebrow'},'Gestão e acompanhamento'),h('h1',null,title),h('p',{className:'a307-description'},description))),action&&h('div',{className:'a307-header-action'},action))}
  function Metrics({items,className=''}){return h('dl',{className:'a307-metrics '+className},items.map(([label,value])=>h('div',{key:label,className:'a307-metric'},h('dt',null,label),h('dd',null,String(value)))))}
  return {ReviewIcon,ManagementIcon,InsightIcon,PageHeader,Metrics};
}
