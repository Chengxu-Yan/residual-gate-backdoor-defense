#!/usr/bin/env bash
# Build the gated repair defense `combo.py` from BackdoorBench's fine-tuning defense.
# Run INSIDE the BackdoorBench repository root (after cloning and patching).
#
# What this does (3 changes):
#   1) copy defense/ft.py -> defense/combo.py
#   2) write outputs under record/<result_file>/defense/combo/
#   3) add `--init_model` so the fine-tuning starts from the PRUNED model (ANP output)
#      instead of the poisoned model.

set -e
cd "$(dirname "$0")/../.."   # -> BackdoorBench root

cp defense/ft.py defense/combo.py

python - <<'PYEOF'
p = 'defense/combo.py'
s = open(p).read()

# 1) output directory
s = s.replace("save_path = 'record/' + result_file + '/defense/ft/'",
              "save_path = 'record/' + result_file + '/defense/combo/'")
s = s.replace("save_prefix='ft',", "save_prefix='combo',")

# 2) initialize from the pruned model when --init_model is given
old = ("model = generate_cls_model(self.args.model,self.args.num_classes)\n"
       "        model.load_state_dict(self.result['model'])")
new = ("model = generate_cls_model(self.args.model,self.args.num_classes)\n"
       "        _init = getattr(self.args, 'init_model', None)\n"
       "        if _init:\n"
       "            _d = torch.load(_init, map_location='cpu', weights_only=False)\n"
       "            model.load_state_dict(_d['model'])\n"
       "        else:\n"
       "            model.load_state_dict(self.result['model'])")
assert old in s, "unexpected ft.py structure; adjust the patch manually"
s = s.replace(old, new)

# 3) register the new CLI argument
arg = ("parser.add_argument('--yaml_path', type=str, "
       "default=\"./config/defense/ft/config.yaml\", help='the path of yaml')")
assert arg in s, "unexpected argument block; adjust the patch manually"
s = s.replace(arg, arg + "\n        parser.add_argument('--init_model', type=str, default=None, "
                         "help='path to the ANP defense_result.pt (combo initialization)')")

open(p, 'w').write(s)
print('defense/combo.py created')
PYEOF

echo "combo.py ready. Example:"
echo "  python defense/combo.py --result_file badnet --yaml_path config/defense/ft/cifar10_mid.yaml \\"
echo "      --dataset cifar10 --init_model record/badnet/defense/anp/defense_result.pt"
