'use strict';
const assert=require('node:assert/strict');
const {test}=require('node:test');
const {currentWeek,dayNumber,closureReason}=require('../mittagstisch.js');
const week=iso=>currentWeek(new Date(iso));
const iso=day=>new Date(day*86400000).toISOString().slice(0,10);
test('Berlin launch preview, real weekday selection, Wednesday and weekend',()=>{
 for(const d of [20,21,22]){const x=week(`2026-11-${d}T12:00:00+01:00`);assert.equal(x.weekIndex,0);assert.equal(x.selection,0);assert.equal(iso(x.monday),'2026-11-23');}
 for(const [d,selection] of [[23,0],[24,1],[25,-1],[26,2],[27,3]]){const x=week(`2026-11-${d}T12:00:00+01:00`);assert.equal(x.weekIndex,0);assert.equal(x.selection,selection);}
 assert.equal(week('2026-11-27T23:59:59+01:00').weekIndex,0);
 const sat=week('2026-11-28T00:00:00+01:00');assert.equal(sat.weekIndex,1);assert.equal(sat.selection,0);assert.equal(iso(sat.monday),'2026-11-30');
 assert.equal(week('2026-11-29T23:59:59+01:00').selection,0);
});
test('12-week repeat never shifts for holidays or closures',()=>{
 const start=dayNumber(2026,11,23);
 for(let n=0;n<120;n++){const day=start+n*7;const x=week(iso(day)+'T12:00:00+01:00');assert.equal(x.weekIndex,n%12);assert.equal(x.selection,0);}
 assert.equal(week('2027-02-12T23:59:59+01:00').weekIndex,11);
 assert.equal(week('2027-02-13T00:00:00+01:00').weekIndex,0);
 for(const d of [8,15])assert.match(closureReason(dayNumber(2027,2,d),[{from:'2027-02-08',to:'2027-02-21'}]),/Betriebsferien/);
 assert.equal(week('2027-02-22T12:00:00+01:00').weekIndex,1);
});
test('Baden-Württemberg fixed and movable holidays in future years',()=>{
 for(const year of [2026,2027,2028,2030,2040])for(const [m,d]of [[1,1],[1,6],[5,1],[10,3],[11,1],[12,25],[12,26]])assert.match(closureReason(dayNumber(year,m,d),[]),/Feiertag/);
 for(const [year,m,d]of [[2027,3,26],[2027,3,29],[2027,5,6],[2027,5,17],[2027,5,27],[2028,4,14],[2028,4,17],[2028,5,25],[2028,6,5],[2028,6,15]])assert.match(closureReason(dayNumber(year,m,d),[]),/Feiertag/);
 assert.equal(closureReason(dayNumber(2027,3,30),[]),'');
});
test('DST, December/January and a client clock in another timezone',()=>{
 for(const [a,b]of [['2027-03-28T00:59:59Z','2027-03-28T01:00:00Z'],['2027-10-31T00:59:59Z','2027-10-31T01:00:00Z']]){assert.equal(week(a).monday,week(b).monday);assert.equal(week(a).selection,0);}
 assert.equal(iso(week('2026-12-31T23:00:00Z').today),'2027-01-01');
 assert.equal(week('2026-12-31T23:00:00Z').selection,3);
 assert.equal(iso(week('2027-01-01T23:00:00Z').monday),'2027-01-04');
 assert.deepEqual(week('2026-11-26T06:00:00-05:00'),week('2026-11-26T12:00:00+01:00'));
});
