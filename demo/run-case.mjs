import fs from 'node:fs';
import { createClient, createAccount } from 'genlayer-js';
import { studionet } from 'genlayer-js/chains';

const key = fs.readFileSync(process.env.HOME + '/workspace/ethpq/.contributor-key', 'utf8').trim();
const account = createAccount(key.startsWith('0x') ? key : '0x' + key);
const client = createClient({ chain: studionet, account });
const address = fs.readFileSync(new URL('./contract-address.txt', import.meta.url), 'utf8').trim();

async function write(functionName, args) {
  const est = await client.estimateTransactionFeesForWrite({ address, functionName, args, value: 0n });
  const hash = await client.writeContract({
    address, functionName, args, value: 0n,
    fees: { distribution: est.distribution, messageAllocations: est.messageAllocations, feeValue: est.feeValue },
  });
  console.log(functionName, 'tx', hash);
  await client.waitForTransactionReceipt({ hash, waitUntil: 'decided', retries: 80, interval: 5000 });
  return hash;
}

// Simulated x402 exchange: buyer agent pays 0.50 USDC for a market brief.
const mandate = 'Deliver a one-paragraph market brief on blue-chip stocks (large, established listed companies) with today\'s direction.';
const delivery = 'Frozen chips are on sale this week. The potato snack aisle has a buy-one-get-one offer on crinkle-cut fries.';
const paymentRef = 'x402:base-sepolia:0.50USDC:demo-receipt-001';

await write('open_case', ['buyer-agent-01', 'seller-agent-07', 500000, mandate, paymentRef]);
const total = await client.readContract({ address, functionName: 'total_cases', args: [] });
const caseId = String(total);
console.log('case', caseId);
await write('submit_delivery', [caseId, delivery]);
await write('adjudicate', [caseId]);
const result = await client.readContract({ address, functionName: 'get_case', args: [caseId] });
console.log('RESULT', result);
fs.writeFileSync(new URL('./case-result.json', import.meta.url), JSON.stringify(JSON.parse(result), null, 2) + '\n');
