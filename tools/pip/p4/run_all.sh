set -e
cd /home/claude/clover/pipwork/p4
python3 lowmesh.py 30000 && python3 bake.py && python3 export.py && python3 tojpg.py
cd /home/claude/clover && ./refresh_test.sh
