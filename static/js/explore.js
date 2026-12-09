
const categories=[
['all','fa-compass','All Mumbai','A little bit of everything the city has to offer.'],
['heritage','fa-landmark','Heritage & History','Historic landmarks and stories of old Bombay.'],
['beaches','fa-water','Beaches & Sea','Sea views, promenades and coastal escapes.'],
['food','fa-utensils','Food & Street Food','Local flavours and famous Mumbai bites.'],
['spiritual','fa-place-of-worship','Spiritual Mumbai','Temples, dargahs and meaningful traditions.'],
['culture','fa-palette','Art & Culture','Museums, galleries and creative neighbourhoods.'],
['shopping','fa-bag-shopping','Shopping & Markets','Markets, street shopping and local finds.'],
['nature','fa-leaf','Nature & Escape','Green spaces, lakes and peaceful breaks.'],
['photo','fa-camera','Photo Spots','Scenic locations and memorable backdrops.'],
['night','fa-moon','Mumbai After Dark','Night views, evening walks and city lights.']];
const places=[
['Gateway of India',['all','heritage','photo','night'],'Heritage','gateway-of-india.jpg','An iconic Mumbai landmark by the waterfront.'],
['Marine Drive',['all','beaches','photo','night'],'Sea & City','Marine drive.jpg',"The Queen's Necklace along Mumbai's coast."],
['Elephanta Caves',['all','heritage','spiritual','nature'],'Heritage','elephanta-caves.jpg','Ancient rock-cut caves and timeless sculptures.'],
['Bandra-Worli Sea Link',['all','photo','night'],'Modern Mumbai','worli-sea-link.jpg','A striking engineering landmark over the sea.'],
['Mumbai Street Food',['all','food'],'Food','Mumbai street food.webp','Taste iconic local favourites and street-side flavours.'],
['Juhu Beach',['all','beaches','photo','night'],'Beach','Versova beach.jpg','A lively beach for walks, snacks and sunsets.'],
['Kala Ghoda',['all','culture','photo','shopping'],'Culture','Kala ghoda.jpg','A cultural district filled with art and history.'],
['Colaba Causeway',['all','shopping','food','night'],'Shopping','colaba causeway.webp','A lively street for shopping, cafés and local finds.'],
['Siddhivinayak Temple',['all','spiritual','heritage'],'Spiritual','Siddhi vinnayak.jpg','One of Mumbai’s best-known temples.'],
['Haji Ali Dargah',['all','spiritual','photo'],'Spiritual','Haji-Ali-Dargah.webp','A landmark shrine set against the sea.'],
['Hanging Gardens',['all','nature','photo'],'Nature','Hanging-Gardens-in-Mumbai-city.jpg','A green escape with views over the city.'],
['Banganga Tank',['all','heritage','spiritual'],'Heritage','Ban ganga.jpg','A historic water tank surrounded by old temples.'],
['Babulnath Temple',['all','spiritual','heritage'],'Spiritual','Babunath temple.jpg','A historic temple on the slopes of Malabar Hill.'],
['Malabar Hill Walkway',['all','nature','photo'],'Nature','The malabar hill elevated walkway.avif','A peaceful elevated walkway among green surroundings.']
];
const categoryGrid=document.getElementById('categoryGrid'),placeGrid=document.getElementById('placeGrid');
if(categoryGrid&&placeGrid){
categoryGrid.innerHTML=categories.map((c,i)=>`<button class="category-card ${i===0?'active':''}" data-cat="${c[0]}"><i class="fa-solid ${c[1]}"></i><b>${c[2]}</b><small>${c[3]}</small></button>`).join('');
function render(key){const list=places.filter(p=>p[1].includes(key));placeGrid.innerHTML=list.map(p=>`<article class="place-card"><img src="/static/images/${p[3]}" alt="${p[0]}" onerror="this.src='/static/images/main.jpg'"><div class="place-card-body"><span class="tag">${p[2]}</span><h3>${p[0]}</h3><p>${p[4]}</p></div></article>`).join('');document.getElementById('resultCount').textContent=`${list.length} ${list.length===1?'place':'places'}`;document.getElementById('resultTitle').textContent=key==='all'?'Popular Mumbai Spots':categories.find(c=>c[0]===key)[2];}
render('all');categoryGrid.addEventListener('click',e=>{const btn=e.target.closest('[data-cat]');if(!btn)return;categoryGrid.querySelectorAll('.category-card').forEach(x=>x.classList.remove('active'));btn.classList.add('active');render(btn.dataset.cat);});
}
