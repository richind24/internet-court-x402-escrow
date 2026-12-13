import fs from 'node:fs';
import { createClient, createAccount } from 'genlayer-js';
import { studionet } from 'genlayer-js/chains';

const key = fs.readFileSync(process.env.HOME + '/workspace/ethpq/.contributor-key', 'utf8').trim();
const account = createAccount(key.startsWith('0x') ? key : '0x' + key);
const client = createClient({ chain: studionet, account });
const code = fs.readFileSync(new URL('../contracts/x402_court_escrow.py', import.meta.url), 'utf8');

const est = await client.estimateTransactionFees();
console.log('fee estimate', est.feeValue.toString());
const hash = await client.deployContract({ code, args: [], fees: { distribution: est.distribution, messageAllocations: est.messageAllocations, feeValue: est.feeValue } });
console.log('deploy tx', hash);
const receipt = await client.waitForTransactionReceipt({ hash, status: 'ACCEPTED', retries: 60, interval: 5000 });
console.log(JSON.stringify(receipt, null, 1).slice(0, 3000));
const address = receipt?.data?.contract_address || receipt?.contractAddress || receipt?.to;
console.log('CONTRACT', address);
if (address) fs.writeFileSync(new URL('./contract-address.txt', import.meta.url), address + '\n');
