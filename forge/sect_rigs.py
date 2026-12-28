"""Landmark IDs for the 19 supplied GLBs, checked against hierarchy and rest poses."""
# pelvis, spine, chest, neck, skull, then shoulder/elbow/wrist and hip/knee/ankle L then R
RIGS = {
'caibangbong2': [34,14,15,16,17,1,8,9,12,10,11,6,4,3,7,5,2],
'caibangquyen-ride3': [45,2,4,11,1,5,6,10,7,8,9,32,33,34,3,29,30],
'conlonthiensu6': [1,2,3,16,17,5,6,11,22,23,24,33,34,35,37,38,39],
'duonggiacung5': [1,2,4,5,21,28,29,30,7,8,9,56,57,58,52,53,54],
'duonggiathuong6': [1,2,4,5,24,7,8,13,50,51,52,63,64,65,67,68,69],
'duongmonamkhi3': [42,1,2,3,18,4,5,6,11,12,13,23,24,25,27,28,29],
'minhgiaothanhchien2': [1,2,15,15,18,17,4,5,16,9,10,51,52,53,49,50,54],
'minhgiaotranbinh4': [2,3,4,5,6,11,12,13,22,23,24,49,50,51,53,54,55],
'ngamydan5': [3,4,5,6,7,22,23,24,38,39,40,78,79,80,85,86,87],
'ngamykiem4': [1,2,4,33,34,71,72,73,6,7,8,117,118,119,114,115,116],
'ngudoccosu-ride2': [1,3,2,2,18,11,12,13,4,5,6,23,24,25,19,20,21],
'ngudoctahiep': [1,7,8,40,13,11,19,31,12,14,28,4,37,38,5,35,36],
'thieulamdao5': [2,3,4,23,5,6,7,8,9,10,11,13,14,15,16,17,18],
'thieulamquyennew6': [1,2,3,34,35,5,6,9,18,19,22,52,53,54,48,49,50],
'thieulamtruong-ride2': [13,31,2,2,1,21,3,9,26,4,5,17,18,19,14,15,16],
'thuyyenlinhnu4': [2,3,5,6,7,27,28,29,13,14,15,40,41,42,43,44,45],
'thuyyenvutien5': [1,2,3,4,21,14,15,16,6,7,8,28,29,30,32,33,34],
'vodangbut2': [1,5,6,7,24,9,10,14,17,18,22,33,34,35,29,30,31],
'vodangkiem2': [44,65,1,2,3,74,73,31,80,67,20,66,41,39,43,42,40],
}
KEYS = 'Hips Spine Chest Neck Head ArmL ElbowL WristL ArmR ElbowR WristR ThighL KneeL FootL ThighR KneeR FootR'.split()
GEAR = ['staff','','staff','bow','halberd','dagger','saber','saber','','saber','','dagger',
        'saber','','staff','','saber','staff','saber']
