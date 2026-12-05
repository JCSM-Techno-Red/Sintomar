// Pure documentary presentation checks. Synthetic terms, no clinical cases.
import assert from 'node:assert/strict';
import {splitStoredTerms,validComparisonPair} from '../frontend/dist/assets/reasoning16.js';

const fake={versao_motor:'19',sintomas_faltantes:['item-a','item-b','item-c']};
assert.deepEqual(splitStoredTerms(fake,['item-b'],{negados_normalizados:['item-a']}),{negados:['item-a'],semRegistro:['item-b','item-c'],origem:'gravada'});
assert.deepEqual(splitStoredTerms(fake,['ITEM-B ']),{negados:['item-b'],semRegistro:['item-a','item-c'],origem:'legado_equivalencias'});
assert.deepEqual(splitStoredTerms({...fake,versao_motor:null},['ITEM-B']),{negados:[],semRegistro:['item-a','item-b','item-c'],origem:'legado_literal'});
assert.deepEqual(splitStoredTerms({...fake,sintomas_faltantes:[]},[],{negados_normalizados:[]}),{negados:[],semRegistro:[],origem:'gravada'});
assert.deepEqual(splitStoredTerms(fake,['item-a'],{negados_normalizados:[]}),{negados:[],semRegistro:fake.sintomas_faltantes,origem:'gravada'});
assert.deepEqual(validComparisonPair([4,6],8),[4,6]);
assert.deepEqual(validComparisonPair([4,6],2),[0,1]);
assert.deepEqual(validComparisonPair([0,0],2),[0,1]);
assert.deepEqual(validComparisonPair([-1,0],3),[0,1]);
assert.deepEqual(validComparisonPair([1,2.5],4),[0,1]);
assert.equal(validComparisonPair([0,1],1),null);
assert.equal(validComparisonPair([0,1],0),null);
console.log('12 verificações documentais: origem persistida/legada, particionamento e comparação com lista reduzida: OK');
