	$('#jenis').on("change",function(){	
		if ($('#jenis').val() == 'tahun') {
			$('#pilihdasar').show();	
			$('#pilihawal').show();
			$('#pilihakhir').show();	
			$('#pilihtahun').hide();
			$('#tahun').val('');						
		}
		else if ($('#jenis').val() == 'bulan') {
			$('#pilihdasar').hide();	
			$('#pilihawal').hide();
			$('#pilihakhir').hide();
			$('#dasar').val('');
			$('#awal').val('');
			$('#akhir').val('');			
			$('#pilihtahun').show();
		}
		else {
			$('#pilihdasar').hide();	
			$('#pilihawal').hide();
			$('#pilihakhir').hide();	
			$('#pilihtahun').hide();				
			$('#dasar').val('');
			$('#awal').val('');
			$('#akhir').val('');
			$('#tahun').val('');
		}
	});
	
	$('#dasar').on("change",function(){
		$.ajax({
			url:"caritahun.php?dasar="+$('#dasar').val(),
			//dataType: 'json',
			success: function(response){								
				$("#awal").html('<option value="">-pilih tahun awal-</option>'+response);
				$("#akhir").html('<option value="">-pilih tahun akhir-</option>'+response);
			},
			dataType:"html"  		
		});
		return false;	
	});
	
	$("#loading").ajaxStart(function(){
			  $(this).show();
		   }).ajaxStop(function(){
			  $(this).hide();
		   });	
	
	$("#cari").click(function() {	
			
			if ($("#jenis").val() == ''){
				alert('Jenis NTP belum dipilih.');
			}
			else if (($("#jenis").val() == 'tahun') && ($("#dasar").val() == '') ) {
				alert('Tahun dasar belum dipilih.');
			}
			else if (($("#jenis").val() == 'tahun') && ($("#dasar").val() != '') && ($("#awal").val() == '') ) {
				alert('Bulan awal belum dipilih.');
			}
			else if (($("#jenis").val() == 'tahun') && ($("#dasar").val() != '') && ($("#akhir").val() == '') ) {
				alert('Bulan akhir belum dipilih.');
			}
			else if (($("#jenis").val() == 'tahun') && ($("#dasar").val() != '') && ($("#akhir").val() < $("#awal").val()) ) {
				alert('Bulan akhir tidak boleh kurang dari tahun awal.');
			}
			else if (($("#jenis").val() == 'bulan') && ($("#tahun").val() == '') ) {
				alert('Tahun belum dipilih.');
			}
			
			else {
			
				var pie;
				var options;
				var maps;
				$.ajax({
					type: "POST",
					url: "carigrafik.php",
					//data: sData,
					data : $('#frmFilter').serialize(),
					//dataType: 'JSON',
					error: function(XMLHttpRequest, textStatus, errorThrown){
						alert('status:' + XMLHttpRequest.status + ', status text: ' + XMLHttpRequest.statusText);
						$("#loader").hide();
					},
					success: function(response) {
						//alert(response);
						resp = JSON.parse(response);
						var tahunawal = resp.tahunawal;
						var tahunakhir = resp.tahunakhir;
						var intervaltahun = resp.intervaltahun;
						var datantpnas = resp.ntpnas;
						var datantupnas = resp.ntupnas;
						var datantptp = resp.ntptp;
						var datantuptp = resp.ntuptp;
						var datantphorti = resp.ntphorti;
						var datantuphorti = resp.ntuphorti;
						var datantpbun = resp.ntpbun;
						var datantupbun = resp.ntupbun;
						var datantpnak = resp.ntpnak;
						var datantupnak = resp.ntupnak;
						var judulsubtitle = resp.subtitle;
						Highcharts.chart('tampilangrafik', {
							chart: {
								zoomType: 'xy'
							},				 
							title: {
								text: ' Tren Perkembangan NTP Nasional' 
							},
							subtitle: {
								text: judulsubtitle
							},
							xAxis: [{
								categories: intervaltahun,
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
								data: datantpnas,
								
							}, {
								name: 'NTUP',
								type: 'spline',
								data: datantupnas,
								
							}]
						});
						
						Highcharts.chart('tampilangrafik2', {
							chart: {
								zoomType: 'xy'
							},				 
							title: {
								text: ' Tren Perkembangan NTP Tanaman Pangan' 
							},
							subtitle: {
								text: judulsubtitle
							},
							xAxis: [{
								categories: intervaltahun,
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
								data: datantptp,
								
							}, {
								name: 'NTUP',
								type: 'spline',
								data: datantuptp,
								
							}]
						});
						
						Highcharts.chart('tampilangrafik3', {
							chart: {
								zoomType: 'xy'
							},				 
							title: {
								text: ' Tren Perkembangan NTP Hortikultura' 
							},
							subtitle: {
								text: judulsubtitle
							},
							xAxis: [{
								categories: intervaltahun,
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
								data: datantphorti,
								
							}, {
								name: 'NTUP',
								type: 'spline',
								data: datantuphorti,
								
							}]
						});
						
						Highcharts.chart('tampilangrafik4', {
							chart: {
								zoomType: 'xy'
							},				 
							title: {
								text: ' Tren Perkembangan NTP Perkebunan' 
							},
							subtitle: {
								text: judulsubtitle
							},
							xAxis: [{
								categories: intervaltahun,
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
								data: datantpbun,
								
							}, {
								name: 'NTUP',
								type: 'spline',
								data: datantupbun,
								
							}]
						});
						
						Highcharts.chart('tampilangrafik5', {
							chart: {
								zoomType: 'xy'
							},				 
							title: {
								text: ' Tren Perkembangan NTP Peternakan' 
							},
							subtitle: {
								text: judulsubtitle
							},
							xAxis: [{
								categories: intervaltahun,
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
								data: datantpnak,
								
							}, {
								name: 'NTUP',
								type: 'spline',
								data: datantupnak,
								
							}]
						});
					}
				});
				//alert('tester');
			
		}
			
	});	 
	
	$("#search").click(function() {
		//alert("Cobain");
		var pData = getData(),
			lvl = $("#level").val(),
			kab = $("#kab").val(),
			prov = $("#prov").val(),
			modul = $("#modul").val();
			//alert(modul);
			$("#loader").show();
			$("#loader").html("<div class='preloader-wrapper'> <div class='preloader'><span></span><span></span><span></span><span></span><span></span><span></span></div></div>");
		
			
			if(modul == 'komoditas'){
				if((lvl == "03") && (kab == "00")){
					alert("Kabupaten Belum Dipilih");
					$("#loader").hide();
				}else if((lvl == "02") && (prov == "00")){
					alert("Provinsi Belum Dipilih");
					$("#loader").hide();
				}else{
					ExportExcel(pData,modul);
				}
			}
			
			if(modul == 'indikator'){
				if((lvl == "03") && (kab == "00")){
					alert("Kabupaten Belum Dipilih");
					$("#loader").hide();
				}else if((lvl == "02") && (prov == "00")){
					alert("Provinsi Belum Dipilih");
					$("#loader").hide();
				}else{
					ExportExcel(pData,modul);
				}
			}
			
			if(modul == 'lokasi' ){
				if((lvl == "03") && (prov == "00")){
					alert("Provinsi Belum Dipilih");
					$("#loader").hide();
				}else{
					
					ExportExcel(pData,modul);
				}
			}
		
	});
	
	
	
		


