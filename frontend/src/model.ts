export function pageLabel(page:number){return 'Page '+page;}
export function validPdf(file:{name:string;size:number}){return file.name.toLowerCase().endsWith('.pdf')&&file.size>0&&file.size<=10*1024*1024;}
