"""fa_apply.py <vanilla db dir> <Freedom Arrow UserData/FreedomArrow dir> <out dir>: same row rules as Freedom Arrow's own loader"""
import json,sys,os,copy
N="Units Abilities UnitAbilities Ammunitions Armors Mobility FlyPresets UnitPropulsions Countries Turrets TurretUnits Weapons TurretWeapons WeaponAmmunitions SensorUnits Sensors SquadMembers SquadWeapons Modifications Options UnitArmors SpecializationAvailabilities Specializations TransportAvailabilities".split()
F="units abilities unit_abilities ammunitions armors mobility fly_presets unit_propulsions countries turrets turret_units weapons turret_weapons weapon_ammunitions sensor_units sensors squad_members squad_weapons modifications options unit_armors specialization_availabilities specializations transport_availabilities".split()
van,fa,out=sys.argv[1:4]; tot=[0,0,0]
for i,(n,f) in enumerate(zip(N,F)):
    rows=json.load(open(f'{van}/{i:02d}.json',encoding='utf-8')); ix={r['Id']:r for r in rows}; cols=set(rows[0])-{'Id'}
    for k,p in json.load(open(f'{fa}/constants/{f}.json',encoding='utf-8')).items():
        k=int(k)
        if p is None: rows.remove(ix.pop(k)); tot[2]+=1; continue
        if k in ix:
            bad=set(p)-set(ix[k]); assert not bad,(n,k,bad); ix[k].update(p); tot[0]+=1
        else:
            assert set(p)==cols,(n,k,set(p)^cols); r=dict(Id=k,**p); rows.append(r); ix[k]=r; tot[1]+=1
    json.dump(rows,open(f'{out}/{i:02d}.json','w',encoding='utf-8'),ensure_ascii=False)
print('edited',tot[0],'added',tot[1],'deleted',tot[2])
