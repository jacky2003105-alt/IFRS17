#!/bin/bash
# 打包原始碼（不含 site 與教材）到 outputs，供寫回使用者電腦
cd /home/claude/ifrs
tar czf /mnt/user-data/outputs/ifrs_src.tgz --exclude=site --exclude=ref --exclude=__pycache__ --exclude=old *.py *.md *.sh src assets figs figsrc tools ui 2>/dev/null
ls -la /mnt/user-data/outputs/ifrs_src.tgz
