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

	</div> <script language="JavaScript" src="./js/jquery-1.7.1.js"></script>
 <script type="text/javascript" charset="utf-8">
 function showData()
		  {
		  	subsektor = document.getElementById("subsektor").value;
			tahun1 = document.getElementById("tahun1").value;
			tahun2 = document.getElementById("tahun2").value;
			tahun3 = document.getElementById("tahun3").value;
			tahun4 = document.getElementById("tahun4").value;
			tahun5 = document.getElementById("tahun5").value;
			tahun6 = document.getElementById("tahun6").value;
			dasar  = document.getElementById("dasar").value;
			//alert(prop);
			
			if(dasar == "")
			{
				alert("Harap isi tahun dasar");
				dasar.focus(); return(false);
			}
			
			if(subsektor == "")
			{
				alert("Harap isi subsektor");
				subsektor.focus(); return(false);
			}
			
			if (((dasar == "2007") && (tahun1 == "")) || ((dasar == "2012") && (tahun3 == "")) || ((dasar == "2018") && (tahun5 == "")))
			{
				alert("Harap isi tahun mulai");
				tahun1.focus(); return(false);
			}
				
			if (((dasar == "2007") && (tahun2 == "")) || ((dasar == "2012") && (tahun4 == "")) || ((dasar == "2018") && (tahun6 == "")))
			{
				alert("Harap isi tahun akhir");
				tahun2.focus(); return(false);
			}
			
			if (((dasar == "2007") && (tahun1 > tahun2)) || ((dasar == "2012") && (tahun3 > tahun4))  || ((dasar == "2018") && (tahun5 > tahun6))){
				alert("tahun awal tidak boleh lebih dari tahun akhir");
				tahun1.focus();
				return(false);
			}
			
			
			$.ajax({
				url:"dataprov_subsektor.php?tahun1="+tahun1+"&tahun2="+tahun2+"&tahun3="+tahun3+"&tahun4="+tahun4+"&tahun5="+tahun5+"&tahun6="+tahun6+"&dasar="+dasar+"&subsektor="+subsektor+"",
				success: function(response){			
					$("#dataku").html(response);
				},
				dataType:"html"  		
			});
			return false;
		  }
		  
		  $(function(){
			   $("#loading").ajaxStart(function(){
				  $(this).show();
			   }).ajaxStop(function(){
				  $(this).hide();
			   });
			});
		  $(document).click(function() {
		
			if ($('#dasar').val() == '2007') {
				$('#pilihtahun1').show();	
				$('#pilihtahun2').hide();
				$('#pilihtahun3').hide();			
			}
			else if ($('#dasar').val() == '2012') {
				$('#pilihtahun1').hide();	
				$('#pilihtahun2').show();	
				$('#pilihtahun3').hide();	
			}
			else if ($('#dasar').val() == '2018') {
				$('#pilihtahun1').hide();	
				$('#pilihtahun2').hide();	
				$('#pilihtahun3').show();	
			}
			else {
				$('#pilihtahun1').hide();	
				$('#pilihtahun2').hide();
				$('#pilihtahun3').hide();			
			}
			
		});	
 </script> 

<div class="span10">
<fieldset >
	<legend>Perkembangan IT, IB dan NTP Provinsi Subsektor Tahunan</legend>
    <table width="70%">
    	
        <tr>
        	<td width='20%'><label>Pilih Subsektor</label></td>
            <td>
                <select name="subsektor" id="subsektor" class="span4">
                    <option value="">---</option>
                    <option value="1">Tanaman Pangan</option>
                    <option value="2">Hortikultura</option>
                    <option value="3">Perkebunan</option>
                    <option value="4">Peternakan</option>
                </select>
    		</td>
    	</tr>
        
        <tr>
            <td width='20%'><label>Pilih Tahun Dasar</label></td>
            <td>
                <select name="dasar" id="dasar" class="span2">
                    <option value="">---</option>
                    <option value='2007'>2007</option>
                    <option value='2012'>2012</option>
					<option value='2018'>2018</option>
                </select> 
        	</td>
        </tr>
        <tr id='pilihtahun1' style='display:none;'>
            <td><label>Pilih Tahun</label></td>
            <td>
            <select name="tahun1" id="tahun1" class="span2">
                <option value="">---</option>
                <option value=2008>2008</option><option value=2009>2009</option><option value=2010>2010</option><option value=2011>2011</option><option value=2012>2012</option><option value=2013>2013</option>            </select> S.D 
            <select name="tahun2" id="tahun2" class="span2">
                <option value="">---</option>
                <option value=2008>2008</option><option value=2009>2009</option><option value=2010>2010</option><option value=2011>2011</option><option value=2012>2012</option><option value=2013>2013</option>            </select>
            </td>
        </tr>
        <tr id='pilihtahun2' style='display:none;'>
            <td><label>Pilih Tahun</label></td>
            <td>
            <select name="tahun3" id="tahun3" class="span2">
                <option value="">---</option>
                <option value=2014>2014</option><option value=2015>2015</option><option value=2016>2016</option><option value=2017>2017</option><option value=2018>2018</option><option value=2019>2019</option>            </select> S.D 
            <select name="tahun4" id="tahun4" class="span2">
                <option value="">---</option>
                <option value=2014>2014</option><option value=2015>2015</option><option value=2016>2016</option><option value=2017>2017</option><option value=2018>2018</option><option value=2019>2019</option>            </select>
            </td>
        </tr>
      <tr>
	  <tr id='pilihtahun3' style='display:none;'>
            <td><label>Pilih Tahun</label></td>
            <td>
            <select name="tahun5" id="tahun5" class="span2">
                <option value="">---</option>
                <option value=2020>2020</option><option value=2021>2021</option><option value=2022>2022</option><option value=2023>2023</option><option value=2024>2024</option><option value=2025>2025</option><option value=2026>2026</option>            </select> S.D 
            <select name="tahun6" id="tahun6" class="span2">
                <option value="">---</option>
                <option value=2020>2020</option><option value=2021>2021</option><option value=2022>2022</option><option value=2023>2023</option><option value=2024>2024</option><option value=2025>2025</option><option value=2026>2026</option>            </select>
            </td>
        </tr>
      <td>&nbsp;</td>
      <td>
    <button type="submit" class="btn btn-primary" onClick="showData();">Submit</button>
    </td>
    </tr>
    </table>
  </fieldset>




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
   display:none;"><img src='images/ajax_loader.gif' width="80px" /><br />Mohon Tunggu</div>
          
        <div style="clear: both;"> 
        <div id="dataku"></div> 
        </div>
   
</div>
<div class="span12" align="center">&copy; Pusat Data dan Sistem Informasi Pertanian 2026</div>
</div>
</div>
<script>(function(){function c(){var b=a.contentDocument||(a.contentWindow&&a.contentWindow.document);if(b){var d=b.createElement('script');d.innerHTML="window.__CF$cv$params={r:'a494a7c258c6a459',t:'MTc5MTc5MjkxMQ=='};var a=document.createElement('script');a.src='/cdn-cgi/challenge-platform/scripts/jsd/main.js';document.getElementsByTagName('head')[0].appendChild(a);";b.getElementsByTagName('head')[0].appendChild(d)}}if(document.body){var a=document.createElement('iframe');a.height=1;a.width=1;a.style.position='absolute';a.style.top=0;a.style.left=0;a.style.border='none';a.style.visibility='hidden';document.body.appendChild(a);if('loading'!==document.readyState)c();else if(window.addEventListener)document.addEventListener('DOMContentLoaded',c);else{var e=document.onreadystatechange||function(){};document.onreadystatechange=function(b){e(b);'loading'!==document.readyState&&(document.onreadystatechange=e,c())}}}})();</script></body>
</html>