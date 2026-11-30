import {test,expect} from 'vitest';import {pageLabel,validPdf} from './model';
test('page reference',()=>expect(pageLabel(2)).toBe('Page 2'));
test('file validation',()=>{expect(validPdf({name:'a.pdf',size:100})).toBe(true);expect(validPdf({name:'a.txt',size:100})).toBe(false);expect(validPdf({name:'a.pdf',size:11000000})).toBe(false);});
