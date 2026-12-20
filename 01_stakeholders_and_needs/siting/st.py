from pyproj import Geod
g=Geod(ellps='WGS84')
S={'Amderma':(69.755,61.676,'lane'),'Sabetta':(71.264,72.073,'hub'),'Dikson':(73.507,80.546,'lane'),
'Dudinka':(69.405,86.177,'supply'),'Cape Sterlegova':(75.417,88.900,'lane'),'Cape Chelyuskin':(77.717,104.300,'lane'),
'Syndassko':(73.250,108.080,'relay'),'Khatanga':(71.980,102.470,'supply'),'Ust-Olenyok':(72.990,119.780,'relay'),
'Tiksi':(71.640,128.870,'hub'),'Kazachye':(70.740,136.220,'relay'),'Chokurdakh':(70.620,147.900,'supply'),
'Andryushkino':(69.170,154.500,'relay'),'Chersky':(68.750,161.330,'supply'),'Pevek':(69.700,170.310,'hub'),
'Cape Schmidt':(68.880,-179.370,'lane')}
H=[('Amderma','Sabetta',424),('Sabetta','Dikson',378),('Dikson','Dudinka',497),('Dikson','Cape Sterlegova',327),
('Cape Sterlegova','Cape Chelyuskin',471),('Cape Chelyuskin','Syndassko',512),('Syndassko','Khatanga',235),
('Syndassko','Ust-Olenyok',375),('Ust-Olenyok','Tiksi',340),('Tiksi','Kazachye',282),('Kazachye','Chokurdakh',429),
('Chokurdakh','Andryushkino',299),('Andryushkino','Chersky',277),('Chersky','Pevek',368),('Pevek','Cape Schmidt',415)]
if __name__=='__main__':
    for a,b,k in H:
        d=g.inv(S[a][1],S[a][0],S[b][1],S[b][0])[2]/1000
        print(f'{a:16s}{b:16s}{k:5d}{d:7.0f}{d-k:+6.0f}')
