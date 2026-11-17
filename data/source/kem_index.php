
<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "https://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">
<html xmlns="https://www.w3.org/1999/xhtml">
<head>
<meta http-equiv="Content-Type" content="text/html; charset=utf-8" />
<script language="JavaScript" src="./js/jquery-1.7.1.js"></script>
<link rel="stylesheet" href="bootstrap/css/bootstrap.min.css" media="screen" />
<script src="bootstrap/js/bootstrap.min.js"/></script>

<title>Basis Data Nilai Tukar Petani (NTP) Kementerian Pertanian</title>

<!-- Global site tag (gtag.js) - Google Analytics -->
<script async src="https://www.googletagmanager.com/gtag/js?id=UA-165010403-1"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());

  gtag('config', 'UA-165010403-1');
</script>

</head>

<body>
<div class="container-fluid">
<div class="navbar">
  <div class="navbar-inner">  
    <a class="brand" href="index.php"><img src="images/logo.gif" alt="noimage" width="25px"/> Basis Data Nilai Tukar Petani (NTP)</a>
        <ul class="nav">
	<li class="divider-vertical"></li>
      <li class="active"><a href="index.php" tabindex="-1">Home</a></li>
	  <li class="divider-vertical"></li>
      <li><a href="konsep.php" tabindex="-1">Konsep & Definisi</a></li>
    </ul>
    
        <a href="login.php"><button class="btn btn-primary pull-right"><span class="icon-user"></span><span class="divider-vertical"></span>Login</button></a>
          </div>
  </div>
  <div class="row-fluid">
<!-- Navigation -->
	<div class="span2">
	<!--
    <ul class="nav nav-tabs nav-stacked">
	  <li class="action"><a tabindex="-1" href="#">NTP Nasional</a></li>
      <li><a tabindex="-1" href="#">NTP Nasional Per Subsektor</a></li>
      <li><a tabindex="-1" href="#">NTP Propinsi</a></li>
      <li><a tabindex="-1" href="#">NTP Propinsi Per Subsektor</a></li>
    </ul>
	-->
	<ul class="nav nav-tabs nav-stacked">
	<li><a tabindex="-1" href="index.php"><i class="icon-list"></i> Beranda</a></li>
	  <li class="dropdown-submenu">
		<a tabindex="-1" href="#"><i class="icon-list"></i> NTP Nasional</a>
		<ul class="dropdown-menu">
		  <li><a tabindex="-1" href="nasgab.php">Data Tahunan</a></li>
          <!--<li><a tabindex="-1" href="nasgab_tw.php">Data Triwulan</a></li>-->
		  <li><a tabindex="-1" href="nasgab_bln.php">Data Bulanan</a></li>
		</ul>
	  </li>
	  <li class="dropdown-submenu">
		<a tabindex="-1" href="#"><i class="icon-list"></i> NTP Nasional Pertanian Sempit</a>
		<ul class="dropdown-menu">
		  <li><a tabindex="-1" href="naspit.php">Data Tahunan</a></li>
           <!--<li><a tabindex="-1" href="naspittw.php">Data Triwulan</a></li>-->
		  <li><a tabindex="-1" href="naspitbul.php">Data Bulanan</a></li>
		</ul>
	  </li>
	  <li class="dropdown-submenu">
		<a tabindex="-1" href="#"><i class="icon-list"></i> NTP Nasional Per Subsektor</a>
		<ul class="dropdown-menu">
		  <li><a tabindex="-1" href="nas_subsektor.php">Data Tahunan</a></li>
          <!--<li><a tabindex="-1" href="nas_subsektor_tw.php">Data Triwulan</a></li>-->
		  <li><a tabindex="-1" href="nas_subsektor_bln.php">Data Bulanan</a></li>
		</ul>
	  </li>
	  <li class="dropdown-submenu">
		<a tabindex="-1" href="#"><i class="icon-list"></i> NTP Provinsi</a>
		<ul class="dropdown-menu">
		  <li><a tabindex="-1" href="provgab.php">Data Tahunan</a></li>
<!--		  <li><a tabindex="-1" href="provgab_tw.php">Data Triwulan</a></li>-->
          <li><a tabindex="-1" href="provgab_bln.php">Data Bulanan</a></li>
		</ul>
	  </li>
	  
	 
	  <li class="dropdown-submenu">
		<a tabindex="-1" href="#"><i class="icon-list"></i> NTP Provinsi Pertanian Sempit</a>
		<ul class="dropdown-menu">
		  <li><a tabindex="-1" href="provsempit.php">Data Tahunan</a></li>
<!--		  <li><a tabindex="-1" href="provgab_tw.php">Data Triwulan</a></li>-->
         <li><a tabindex="-1" href="provsempit_bln.php">Data Bulanan</a></li>
		</ul>
	  </li>

	  <li class="dropdown-submenu">
		<a tabindex="-1" href="#"><i class="icon-list"></i> NTP Provinsi Per Subsektor</a>
		<ul class="dropdown-menu">
		  <li><a tabindex="-1" href="prov_subsektor.php">Data Tahunan</a></li>
          <!--<li><a tabindex="-1" href="prov_subsektor_tw.php">Data Triwulan</a></li>-->
		  <li><a tabindex="-1" href="prov_subsektor_bln.php">Data Bulanan</a></li>
		</ul>
	  </li>
            
	</ul>

	</div> <!-- Main --> 
 
<style>
	.highcharts-figure,
	.highcharts-data-table table {
		min-width: 180px;
		max-width: 400px;
		margin: 1em auto;
	}

	
	.kotak{
		padding: 8px 35px 8px 14px;   
		text-shadow: 0 1px 0 rgb(255 255 255 / 50%);
		border: 1px solid #fbeed5;  
		border-radius: 4px;
		width:100%;
		border-color: #bebec5;
		margin: 10px 0px;
	}
</style>
<div class="span10">		
	<div style="margin-bottom:50px"> 
		<h2>Basis Data Nilai Tukar Petani (NTP)</h2>			
	</div>
	<div class="well">
		<form role="form" id="frmFilter" name="frmFilter" >
			<div class="span2">
				<select name="jenis" id="jenis" >
					<option value="">-Pilih Jenis Laporan-</option>
					<option value='tahun'>Tahunan</option>
					<option value='bulan'>Bulanan</option>
				</select> 
			</div>
			<div class="span2" style="display:none" id="pilihdasar">			
				<select name="dasar" id="dasar" >
					<option value="">-Pilih Tahun Dasar-</option>
					<option value='2007'>2007</option>
					<option value='2012'>2012</option>
					<option value='2018'>2018</option>
				</select> 
			</div>
			<div class="span2" style="display:none" id="pilihawal">			
				<select name="awal" id="awal" >
					<option value="">-Pilih Tahun Awal-</option>				
				</select> 
			</div>
			<div class="span2" style="display:none" id="pilihakhir">			
				<select name="akhir" id="akhir" >
					<option value="">-Pilih Tahun Akhir-</option>				
				</select> 
			</div>
			<div class="span2" style="display:none" id="pilihtahun">			
				<select name="tahun" id="tahun" >
					<option value="">-Pilih Tahun -</option>
					<option value="2008">2008</option><option value="2009">2009</option><option value="2010">2010</option><option value="2011">2011</option><option value="2012">2012</option><option value="2013">2013</option><option value="2014">2014</option><option value="2015">2015</option><option value="2016">2016</option><option value="2017">2017</option><option value="2018">2018</option><option value="2019">2019</option><option value="2020">2020</option><option value="2021">2021</option><option value="2022">2022</option><option value="2023">2023</option><option value="2024">2024</option><option value="2025">2025</option><option value="2026">2026</option>				</select> 
			</div>
			<div class="span2" >			
				<button type="button" class="btn btn-primary" id="cari">Cari</button>
				
			</div>	
		</form>
	</div>
	<div style="width:95%">
		<div id="tampilangrafik" class="kotak "></div>
	</div>
	<div >
		<div style="width:98%" >
			<div id="tampilangrafik2" class="kotak " style="float:left; width:45%;"></div>
			<div id="tampilangrafik3" class="kotak " style="float:right; width:45%;"></div>
			<div style="clear:both"></div>
		</div>
		<div style="width:98%" >
			<div id="tampilangrafik4" class="kotak " style="float:left; width:45%;"></div>
			<div id="tampilangrafik5" class="kotak " style="float:right; width:45%;"></div>
			<div style="clear:both"></div>
		</div>
	</div>
</div>
 <div id="loading" style="position:fixed;
   top:40%;
   right:40%;
   background-color:#FFF;
   border:3px solid #000;
   padding:5px 7px;
   border-radius:5px;
   -moz-border-radius: 5px;
   -webkit-border-radius: 5px;
   z-index:3000;
   display:none;"><img src='./images/ajax_loader.gif' width="80px" /><br />Mohon Tunggu</div>
         </div>

<script src="https://bdsp2.pertanian.go.id/bdsp/plugins/jquery/jquery-1.12.0.min.js"></script>
<script src="https://code.highcharts.com/maps/highmaps.js"></script>
<script src="https://code.highcharts.com/maps/modules/exporting.js"></script>



<script src="https://code.highcharts.com/10/highcharts.js"></script>
<script src="https://code.highcharts.com/modules/series-label.js"></script>
<script src="https://code.highcharts.com/modules/exporting.js"></script>
<script src="https://code.highcharts.com/modules/export-data.js"></script>
<script src="https://code.highcharts.com/modules/accessibility.js"></script>

<script src="./js/actSearch.js"></script>
<script language="javascript">
	
		
	 
	function load_grafik( ){
		Highcharts.chart('tampilangrafik', {
			chart: {
				zoomType: 'xy'
			},				 
			title: {
				text: ' Tren Perkembangan NTP Nasional' 
			},
			subtitle: {
				text: 'Tahun '+ '2020 - 2025'
			},
			xAxis: [{
				categories: [2020,2021,2022,2023,2024,2025],
				crosshair: true
			}],
			yAxis: [{ // Primary yAxis
				labels: {
					format: '{value} ',
					style: {
						color: Highcharts.getOptions().colors[1]
					}
				},
				 min: 90,
				/*startOnTick: true, */
				title: {
					text: '',
					style: {
						color: Highcharts.getOptions().colors[1]
					}
				}
			}, { // Secondary yAxis
				title: {
					text: '',
					style: {
						color: Highcharts.getOptions().colors[0]
					}
				},		
				min: 90,					
				labels: {
					format: '{value} ',
					style: {
						color: Highcharts.getOptions().colors[0]
					}
				},
				opposite: true
			}],
			tooltip: {
				shared: true
			},				
			
			
			series: [{
				name: 'NTP',
				type: 'spline',
				data: [101.65,104.64,109.73,112.46,119.62,123.26],
				
			}, {
				name: 'NTUP',
				type: 'spline',
				data: [102.17,104.95,109.87,113.21,122.27,127.04],
				
			}]
		});
	}
	
	function load_grafik2( ){
		Highcharts.chart('tampilangrafik2', {
			chart: {
				zoomType: 'xy'
			},				 
			title: {
				text: ' Tren Perkembangan NTP Tanaman Pangan' 
			},
			subtitle: {
				text: 'Tahun '+ '2020 - 2025'
			},
			xAxis: [{
				categories: [2020,2021,2022,2023,2024,2025],
				crosshair: true
			}],
			yAxis: [{ // Primary yAxis
				labels: {
					format: '{value} ',
					style: {
						color: Highcharts.getOptions().colors[1]
					}
				},
				 min: 90,
				title: {
					text: '',
					style: {
						color: Highcharts.getOptions().colors[1]
					}
				}
			}, { // Secondary yAxis
				title: {
					text: '',
					style: {
						color: Highcharts.getOptions().colors[0]
					}
				},		
				min: 90,					
				labels: {
					format: '{value} ',
					style: {
						color: Highcharts.getOptions().colors[0]
					}
				},
				opposite: true
			}],
			tooltip: {
				shared: true
			},				
			legend: {
				align: 'horizontal',
				verticalAlign: 'top',
				layout: 'vertical',
				x: 150,
				y: 250
			},
			
			series: [{
				name: 'NTP',
				type: 'spline',
				data: [101.43,98.21,98.82,107.63,110.45,110.92],
				
			}, {
				name: 'NTUP',
				type: 'spline',
				data: [102.03,98.52,99.23,108.69,113.04,114.53],
				
			}]
		});
	}
	
	function load_grafik3( ){
		Highcharts.chart('tampilangrafik3', {
			chart: {
				zoomType: 'xy'
			},				 
			title: {
				text: ' Tren Perkembangan NTP Hortikultura' 
			},
			subtitle: {
				text: 'Tahun '+ '2020 - 2025'
			},
			xAxis: [{
				categories: [2020,2021,2022,2023,2024,2025],
				crosshair: true
			}],
			yAxis: [{ // Primary yAxis
				labels: {
					format: '{value} ',
					style: {
						color: Highcharts.getOptions().colors[1]
					}
				},
				 min: 90,
				title: {
					text: '',
					style: {
						color: Highcharts.getOptions().colors[1]
					}
				}
			}, { // Secondary yAxis
				title: {
					text: '',
					style: {
						color: Highcharts.getOptions().colors[0]
					}
				},		
				min: 90,					
				labels: {
					format: '{value} ',
					style: {
						color: Highcharts.getOptions().colors[0]
					}
				},
				opposite: true
			}],
			tooltip: {
				shared: true
			},				
			legend: {
				align: 'horizontal',
				verticalAlign: 'top',
				layout: 'vertical',
				x: 150,
				y: 250
			},
			
			series: [{
				name: 'NTP',
				type: 'spline',
				data: [101.28,101.59,108.74,111.75,117.71,124.68],
				
			}, {
				name: 'NTUP',
				type: 'spline',
				data: [101.40,101.83,109.31,113.51,121.79,129.56],
				
			}]
		});
	}
	
	function load_grafik4( ){
		Highcharts.chart('tampilangrafik4', {
			chart: {
				zoomType: 'xy'
			},				 
			title: {
				text: ' Tren Perkembangan NTP Perkebunan' 
			},
			subtitle: {
				text: 'Tahun '+ '2020 - 2025'
			},
			xAxis: [{
				categories: [2020,2021,2022,2023,2024,2025],
				crosshair: true
			}],
			yAxis: [{ // Primary yAxis
				labels: {
					format: '{value} ',
					style: {
						color: Highcharts.getOptions().colors[1]
					}
				},
				 min: 90,
				title: {
					text: '',
					style: {
						color: Highcharts.getOptions().colors[1]
					}
				}
			}, { // Secondary yAxis
				title: {
					text: '',
					style: {
						color: Highcharts.getOptions().colors[0]
					}
				},		
				min: 90,					
				labels: {
					format: '{value} ',
					style: {
						color: Highcharts.getOptions().colors[0]
					}
				},
				opposite: true
			}],
			tooltip: {
				shared: true
			},				
			legend: {
				align: 'horizontal',
				verticalAlign: 'top',
				layout: 'vertical',
				x: 150,
				y: 250
			},
			
			series: [{
				name: 'NTP',
				type: 'spline',
				data: [104.32,120.97,126.22,128.49,149.10,160.07],
				
			}, {
				name: 'NTUP',
				type: 'spline',
				data: [105.23,121.67,125.18,127.67,151.22,163.77],
				
			}]
		});
	}
	
	function load_grafik5( ){
		Highcharts.chart('tampilangrafik5', {
			chart: {
				zoomType: 'xy'
			},				 
			title: {
				text: ' Tren Perkembangan NTP Peternakan' 
			},
			subtitle: {
				text: 'Tahun '+ '2020 - 2025'
			},
			xAxis: [{
				categories: [2020,2021,2022,2023,2024,2025],
				crosshair: true
			}],
			yAxis: [{ // Primary yAxis
				labels: {
					format: '{value} ',
					style: {
						color: Highcharts.getOptions().colors[1]
					}
				},
				 min: 90,
				title: {
					text: '',
					style: {
						color: Highcharts.getOptions().colors[1]
					}
				}
			}, { // Secondary yAxis
				title: {
					text: '',
					style: {
						color: Highcharts.getOptions().colors[0]
					}
				},		
				min: 90,					
				labels: {
					format: '{value} ',
					style: {
						color: Highcharts.getOptions().colors[0]
					}
				},
				opposite: true
			}],
			tooltip: {
				shared: true
			},				
			legend: {
				align: 'horizontal',
				verticalAlign: 'top',
				layout: 'vertical',
				x: 150,
				y: 250
			},
			
			series: [{
				name: 'NTP',
				type: 'spline',
				data: [98.09,99.19,101.24,101.81,102.48,101.49],
				
			}, {
				name: 'NTUP',
				type: 'spline',
				data: [97.87,98.72,101.57,103.05,104.78,104.60],
				
			}]
		});
	}
	
	$(function() {
		load_grafik();
		load_grafik2();
		load_grafik3();
		load_grafik4();
		load_grafik5();

		$('#jenis').val('bulan').change();
		// pilih tahun terakhir secara otomatis
		var lastYear = $('#tahun option').last().val();
		if (lastYear) $('#tahun').val(lastYear).change();
		$('#cari').click();
	});
		
	
</script>

<div class="span12" align="center">&copy; Pusat Data dan Sistem Informasi Pertanian 2026</div>
</div>
</div>
<script>(function(){function c(){var b=a.contentDocument||(a.contentWindow&&a.contentWindow.document);if(b){var d=b.createElement('script');d.innerHTML="window.__CF$cv$params={r:'a494a7227bbcfd8f',t:'MTc5MTc5Mjg4Ng=='};var a=document.createElement('script');a.src='/cdn-cgi/challenge-platform/scripts/jsd/main.js';document.getElementsByTagName('head')[0].appendChild(a);";b.getElementsByTagName('head')[0].appendChild(d)}}if(document.body){var a=document.createElement('iframe');a.height=1;a.width=1;a.style.position='absolute';a.style.top=0;a.style.left=0;a.style.border='none';a.style.visibility='hidden';document.body.appendChild(a);if('loading'!==document.readyState)c();else if(window.addEventListener)document.addEventListener('DOMContentLoaded',c);else{var e=document.onreadystatechange||function(){};document.onreadystatechange=function(b){e(b);'loading'!==document.readyState&&(document.onreadystatechange=e,c())}}}})();</script></body>
</html>