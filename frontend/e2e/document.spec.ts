import {test,expect} from '@playwright/test';
test('upload PDF and ask with page citations',async({page})=>{
 await page.goto('/');
 await page.getByLabel('Email').fill('browser@example.com');await page.getByLabel('Password').fill('Browser-password-123');
 await page.getByRole('button',{name:'Create account'}).click();
 await page.getByLabel('Upload PDF').setInputFiles('sample.pdf');
 await expect(page.getByRole('heading',{name:'sample.pdf'})).toBeVisible();
 await page.getByLabel('Question').fill('What is the project budget?');
 await page.getByRole('button',{name:'Ask',exact:true}).click();
 await expect(page.locator('.answer')).toContainText('5000 euros');
 await expect(page.getByText('[1] Page 1',{exact:true})).toBeVisible();
 await page.getByText('[1] Page 1',{exact:true}).click();
 await page.screenshot({path:'test-results/dashboard.png',fullPage:true});
});
