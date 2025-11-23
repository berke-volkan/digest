import {query,mutation } from "./_generated/server";
import {v} from "convex/values";

export const isBlacklisted = query({
  args: {},
  handler: async (ctx) => {
    return await ctx.db.query("blacklisted_channels").collect();
  }
});

export const isWhitelisted = query({
  args: {},
  handler: async (ctx) => {
    return await ctx.db.query("whitelisted_channels").collect();
  }
});

export const isRequested = query({
  args: {},
  handler: async (ctx) => {
    return await ctx.db.query("requested_channels").collect();
  }
});
export const invite = mutation({
  args: {
    chId: v.string(),
  },
  handler: async (ctx, args) => {

    const id = await ctx.db.insert("requested_channels", { chid:args.chId });
    return id;
  },
});

export const blacklist = mutation({
  args: {
    chId: v.string(),
  },
  handler: async (ctx, args) => {

    const id = await ctx.db.insert("blacklisted_channels", { chid:args.chId });
    return id;
  },
});


export const whitelist = mutation({
  args: {
    chId: v.string(),
  },
  handler: async (ctx, args) => {

    const id = await ctx.db.insert("whitelisted_channels", { chid:args.chId });
    return id;
  },
});