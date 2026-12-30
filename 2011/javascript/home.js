var mycarousel_itemList = [
 {url: '../patrocinadores/adaptworks.png', title: 'AdaptWorks', link: 'http://www.adaptworks.com.br'},
 {url: '../patrocinadores/globo.png', title: 'Globo.com', link: 'http://www.globo.com'},
 {url: '../patrocinadores/grupofortes.png', title: 'Grupo Fortes', link: 'http://www.grupofortes.com.br'},
 {url: '../patrocinadores/massimus.png', title: 'Massimus', link: 'http://www.massimus.com'},
 {url: '../patrocinadores/pitang.png', title: 'Pitang', link: 'http://www.pitang.com.br'},
 {url: '../patrocinadores/lambda3.png', title: 'Lambda3', link: 'http://www.lambda3.com.br/'},
 {url: '../patrocinadores/lean_institute.png', title: 'Lean Institute Brasil', link: 'http://www.lean.org.br'},
 {url: '../patrocinadores/rally.png', title: 'Rally', link: 'http://www.rallydev.com/'},
 {url: '../patrocinadores/scrumorg.png', title: 'Scrum.Org', link: 'http://www.scrum.org/'},
 {url: '../patrocinadores/aspec.jpg', title: 'ASPEC', link: 'http://www.aspec.com.br'},
 {url: '../patrocinadores/atlantico.png', title: 'Atlântico', link: 'http://www.atlantico.com.br'},
 {url: '../patrocinadores/caelum.png', title: 'Caelum', link: 'http://www.caelum.com.br'},
 {url: '../patrocinadores/triadworks.png', title: 'TriadWorks', link: 'http://www.triadworks.com.br'}
];

function mycarousel_itemVisibleInCallback(carousel, item, i, state, evt)
{
 // The index() method calculates the index from a
 // given index who is out of the actual item range.
 var idx = carousel.index(i, mycarousel_itemList.length);
 carousel.add(i, mycarousel_getItemHTML(mycarousel_itemList[idx - 1]));
};

function mycarousel_itemVisibleOutCallback(carousel, item, i, state, evt)
{
 carousel.remove(i);
};

function mycarousel_getItemHTML(item) {
	return '<a href="' + item.link + '"><img src="' + item.url + '" alt="' + item.title + '" /></a>';
};

$(document).ready(function() {
    $('#mycarousel').jcarousel({
        auto: 4,
				scroll: 1,
				wrap: 'circular',
				buttonNextHTML: null,
				buttonPrevHTML: null,
				itemVisibleInCallback: {onBeforeAnimation: mycarousel_itemVisibleInCallback},
				itemVisibleOutCallback: {onAfterAnimation: mycarousel_itemVisibleOutCallback}
    });
});
