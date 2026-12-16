
document.addEventListener('DOMContentLoaded',function(){
  var params=new URLSearchParams(location.search);
  var model=params.get('model');
  if(model){var f=document.getElementById('f-product');if(f&&!f.value)f.value=model;}
  document.querySelectorAll('.filters').forEach(function(bar){
    bar.addEventListener('click',function(e){
      if(e.target.tagName!=='BUTTON')return;
      bar.querySelectorAll('button').forEach(function(b){b.classList.remove('active')});
      e.target.classList.add('active');
      var cat=e.target.getAttribute('data-filter');
      document.querySelectorAll('[data-category]').forEach(function(card){
        card.style.display=(cat==='All'||card.getAttribute('data-category')===cat)?'':'none';
      });
    });
  });
});
